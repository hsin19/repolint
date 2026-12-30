"""Versions that stand in more than one place."""

import json
import re
import sys
from collections.abc import Iterator
from functools import cache
from pathlib import Path
from typing import NamedTuple

from repolint.diagnostic import Diagnostic
from repolint.parse import Text, mapping, place, text_of
from repolint.repository import Repository, run
from repolint.rule import rule
from repolint.rules.documents import RECORD

NUMBER = r"(\d+(?:\.\d+)*)"
DOCKERFILE = r"Dockerfile[^/]*$"
FROM = r"^FROM (?:--platform=\S+ )?(?:\S+/)?"
MAJOR = r"(\d+)"
# Four digits after a name are a port: postgres:5432.
TAG = r"(\d{1,3}(?:\.\d+)*)\b"
# Where a version of each stands: in which files, and on what line.
PLACES = {
    "Node.js": [
        (r"(^|/)\.(node-version|nvmrc)$", rf"^v?{NUMBER}"),
        (DOCKERFILE, rf"{FROM}node:{NUMBER}"),
        # The oldest that works, and types that have no release for each of Node's: only the major has to agree.
        (r"(^|/)package\.json$", rf'"node": "[\^~>=<v ]*{MAJOR}'),
        (r"(^|/)(package\.json|pnpm-workspace\.yaml)$", rf"['\"]@types/node['\"]: ['\"]?[\^~]?{MAJOR}"),
    ],
    "Python": [
        (r"(^|/)\.python-version$", rf"^{NUMBER}"),
        (DOCKERFILE, rf"{FROM}python:{NUMBER}"),
    ],
    ".NET": [
        (r"(^|/)global\.json$", rf'"version": "{NUMBER}'),
        (r"\.(props|csproj)$", rf"<TargetFramework>net{NUMBER}"),
        (rf"\.(ya?ml|md)$|{DOCKERFILE}", rf"\bdotnet/\S*?:{NUMBER}"),
    ],
    "Go": [
        (r"(^|/)go\.mod$", rf"^go {NUMBER}"),
        (DOCKERFILE, rf"{FROM}golang:{NUMBER}"),
    ],
}
IMAGE = re.compile(r"^\s*(?:- )?(?:image:|FROM(?: --platform=\S+)?) ['\"]?([a-z][\w./-]*):\d", re.MULTILINE)
# The images of the languages above.
COVERED = re.compile(r"(^|/)(node|python|golang|dotnet/[^/]+)$")
RELEASE = re.compile(r"\d+\.\d+\.\d+(-[\w.]+)?")
# The packages that have the version of Vitest: all of its own but two.
VITEST = re.compile(r"vitest|@vitest/(?!coverage-c8$|eslint-plugin$).+")


class Pin(NamedTuple):
    version: tuple[int, ...]
    file: str
    line: int
    column: int
    text: str


def pins(repo: Repository, files: str, line: str) -> Iterator[Pin]:
    for file in repo.written:
        if re.search(files, file) and not RECORD.search(file):
            text = repo.text(file)
            for found in re.finditer(line, text, re.MULTILINE):
                version = tuple(int(number) for number in found[1].split("."))
                yield Pin(version, file, *place(text, found.start(1)), found[1])


def differ(one: Pin, other: Pin) -> bool:
    """Whether they contradict each other: 3.14 and 3.14.2 do not."""
    both = min(len(one.version), len(other.version))
    return one.version[:both] != other.version[:both]


@rule
def mismatched_version(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that a version is the same everywhere it stands. It knows Node.js, Python, .NET, Go, and every image that a
    Dockerfile or a compose file names, and looks for them in documents too, but not in decision records and
    changelogs. `3.14` and `3.14.2` are the same.

    ## Why is this bad?
    The tests pass on one version, and what is deployed runs on the other. Dependabot updates some of the places and
    not the rest.

    ## Example
    `compose.yaml` has `postgres:18.7`, and a test starts `postgres:18.6`.
    """
    everywhere = {name: [pin for where in places for pin in pins(repo, *where)] for name, places in PLACES.items()}
    images = {
        found[1] for file in repo.matching(r"(Dockerfile|compose)[^/]*$") for found in IMAGE.finditer(repo.text(file))
    }
    for image in sorted(images):
        if not COVERED.search(image):
            everywhere[f"`{image}`"] = list(pins(repo, "", rf"(?:^|[\s'\"=]){re.escape(image)}:{TAG}"))
    for name, found in everywhere.items():
        for pin in found:
            newer = max((other for other in found if other.version > pin.version and differ(pin, other)), default=None)
            if newer:
                yield Diagnostic(
                    f"{name} is {pin.text} here and {newer.text} in {newer.file}:{newer.line}",
                    pin.file,
                    pin.line,
                    pin.column,
                    len(pin.text),
                    "Only one of them can be what runs. Move them together.",
                )


@cache
def dependencies(release: str) -> dict[str, str]:
    """What a release of Vite+ depends on. That never changes."""
    said = run("npm", "view", f"vite-plus@{release}", "dependencies", "--json", expect=(0,)).stdout
    return {str(name): str(version) for name, version in mapping(json.loads(said)).items()}


def mismatches(repo: Repository, file: str) -> Iterator[tuple[str, Text, str, str]]:
    """What the catalog has in another version than its Vite+: the name, that version, the right one, the release."""
    catalog = mapping(mapping(repo.yaml(file)).get("catalog"))
    release = text_of(catalog.get("vite-plus"))
    if not RELEASE.fullmatch(release):
        return
    for name, said in catalog.items():
        source = "vitest" if VITEST.fullmatch(name) else name
        if source in ("vite", "vitest") and (version := text_of(said)):
            # The first releases had other names for them.
            right = dependencies(release).get(source, version)
            if version != right:
                yield name, version, right, release


@rule
def mismatched_vite_plus(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that the catalog in `pnpm-workspace.yaml` has the `vite` and `vitest` that its version of Vite+ comes with.
    It asks npm which those are. The packages of Vitest, such as `@vitest/coverage-v8`, have to be of the same version
    as `vitest`.

    ## Why is this bad?
    With another `vite`, `vp build` refuses to run. With another `vitest` nothing says so, and the tests run on one that
    this Vite+ was not made for. Dependabot does not know that they belong together, and can move `vite-plus` alone.

    `vp migrate` moves them together too, but it can replace ESLint with Oxlint, which does not read the template of a
    Svelte component. `--fix` changes nothing but the versions.

    ## Example
    ```yaml
    catalog:
      vite: npm:@voidzero-dev/vite-plus-core@8.4.4001
      vite-plus: 1.12.0
    ```

    Use instead:
    ```yaml
    catalog:
      vite: npm:@voidzero-dev/vite-plus-core@8.4.5000
      vite-plus: 1.12.0
    ```
    """
    for file in repo.matching(r"(^|/)pnpm-workspace\.yaml$"):
        for name, version, right, release in mismatches(repo, file):
            yield Diagnostic(
                f"`{name}` is {version} here, and Vite+ {release} comes with {right}",
                file,
                version.line,
                version.column,
                len(version),
                "Move them together, with `repolint check --fix` or by hand, and then run `pnpm install`.",
                fixable=True,
            )


@mismatched_vite_plus.fixed_by
def align(repo: Repository, found: list[Diagnostic]) -> None:
    for file in sorted({each.file for each in found}):
        lines = repo.text(file).split("\n")
        places = {(each.line, each.column) for each in found if each.file == file}
        # From the right, so that what is still to come in a line stays where it is.
        for _, version, right, _ in sorted(mismatches(repo, file), key=lambda each: -each[1].column):
            line, start = lines[version.line - 1], version.column - 1
            written = re.compile(rf"""(["']?){re.escape(version)}\1""").match(line, start)
            if (version.line, version.column) in places and written:
                lines[version.line - 1] = line[:start] + right + line[written.end() :]
        if (text := "\n".join(lines)) != repo.text(file):
            Path(file).write_text(text, encoding="utf-8")
            # The lock file still has the old ones, and with nothing left to report nobody would say so.
            print(f"repolint: {file} has other versions now: run `pnpm install` in that folder", file=sys.stderr)
