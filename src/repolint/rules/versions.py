"""Versions that stand in more than one place."""

import re
from collections.abc import Iterator
from typing import NamedTuple

from repolint.diagnostic import Diagnostic
from repolint.parse import place
from repolint.repository import Repository
from repolint.rule import rule

NUMBER = r"(\d+(?:\.\d+)*)"
FROM = r"^FROM (?:--platform=\S+ )?(?:\S+/)?"
MAJOR = r"(\d+)"
# Four digits after a name are a port: postgres:5432.
TAG = r"(\d{1,3}(?:\.\d+)*)\b"
# Where a version of each stands: in which files, and on what line.
PLACES = {
    "Node.js": [
        (r"(^|/)\.(node-version|nvmrc)$", rf"^v?{NUMBER}"),
        (r"(^|/)[^/]*Dockerfile[^/]*$", rf"{FROM}node:{NUMBER}"),
        # The oldest that works, and types that have no release for each of Node's: only the major has to agree.
        (r"(^|/)package\.json$", rf'^\s*"node": "\D*{MAJOR}'),
        (r"(^|/)(package\.json|pnpm-workspace\.yaml)$", rf"^\s*['\"]?@types/node['\"]?: ['\"]?[\^~]?{MAJOR}"),
    ],
    "Python": [
        (r"(^|/)\.python-version$", rf"^{NUMBER}"),
        (r"(^|/)[^/]*Dockerfile[^/]*$", rf"{FROM}python:{NUMBER}"),
    ],
    ".NET": [
        (r"(^|/)global\.json$", rf'^\s*"version": "{NUMBER}'),
        (r"\.(props|csproj)$", rf"<TargetFramework>net{NUMBER}"),
        (r"\.ya?ml$|(^|/)[^/]*Dockerfile[^/]*$", rf"\bdotnet/\S*?:{NUMBER}"),
    ],
    "Go": [
        (r"(^|/)go\.mod$", rf"^go {NUMBER}"),
        (r"(^|/)[^/]*Dockerfile[^/]*$", rf"{FROM}golang:{NUMBER}"),
    ],
}
IMAGE = re.compile(r"^\s*(?:- )?(?:image:|FROM(?: --platform=\S+)?) ['\"]?([a-z][\w./-]*):\d", re.MULTILINE)
COVERED = ("node", "python", "golang")


class Pin(NamedTuple):
    version: tuple[int, ...]
    file: str
    line: int
    column: int
    text: str


def pins(repo: Repository, files: str, line: str) -> Iterator[Pin]:
    for file in repo.written:
        if re.search(files, file):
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
    Dockerfile or a compose file names. `3.14` and `3.14.2` are the same.

    ## Why is this bad?
    The tests pass on one version, and what is deployed runs on the other. Dependabot updates some of the places and
    not the rest.

    ## Example
    `compose.yaml` has `postgres:18.7`, and a test starts `postgres:18.6`.
    """
    everywhere = {name: [pin for where in places for pin in pins(repo, *where)] for name, places in PLACES.items()}
    images = {
        found[1]
        for file in repo.matching(r"(^|/)[^/]*(Dockerfile|compose)[^/]*$")
        for found in IMAGE.finditer(repo.text(file))
    }
    for image in sorted(images):
        if image.rpartition("/")[2] not in COVERED:
            everywhere[f"`{image}`"] = list(pins(repo, r"(?<!\.md)$", rf"(?:^|[\s'\"=]){re.escape(image)}:{TAG}"))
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
                    "What is tested is not what runs. Move them together.",
                )
