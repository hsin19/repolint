"""Documents and config files."""

import os
import re
import shutil
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

from repolint.diagnostic import Diagnostic
from repolint.parse import mapping, prose
from repolint.repository import Repository, Stop, run
from repolint.rule import optional_rule, rule
from repolint.rules.workflows import WORKFLOW

# The version Vite+ has, so that both agree in a repository with projects that use it.
OXFMT = ("npx", "--yes", "oxfmt@0.84.0", "--no-error-on-unmatched-pattern")
# What says that a folder is formatted by something else.
FORMATTER = re.compile(r"(?:^|/)(?:\.prettierrc(?:\.\w+)?|prettier\.config\.\w+|\.?biome\.jsonc?|\.?dprint\.jsonc?)$")
OXFMT_ERROR = re.compile(r"^ +x (.+)\n +,-\[(.+?):(\d+):(\d+)\]$", re.MULTILINE)

LINK = re.compile(r'\]\(<?([^)>\s]+)|^\s*\[[^\]^][^\]]*\]:\s+<?([^>\s]+)|\b(?:src|href)="([^"]+)"')
CODE = re.compile(r"`([^`]+)`")
PATH = re.compile(r"[\w@.+~-]+(?:/[\w@.+~-]+)*/?")
# In these, a path says what was there at the time.
RECORD = re.compile(r"(?:^|/)(?:adr|adrs|decisions)/|(?:^|/)CHANGELOG[^/]*$")
ADR = re.compile(r"docs/adr/(\d{4})(?:-[a-z0-9]+)+\.md")
# A line of a list, a table or a drawing that begins with the name of a workflow, unless it links to another repository.
LISTED = re.compile(r"\s*(?:[-*+|]\s+\[?[`*]*)?([\w.-]+\.ya?ml)\b(?![`*]*\]\(http)")


def layout(config: Path | None) -> tuple[str, ...]:
    return ("-c", str(config)) if config else ()


@rule
def oxfmt(repo: Repository, config: Path | None = None) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks the layout of Markdown, JSON, YAML and TOML files with [oxfmt](https://oxc.rs/docs/guide/usage/formatter).
    A project that configures Prettier, Biome, dprint or the formatter of Vite+ formats its own.

    ## Why is this bad?
    When layout is not decided once, every change can carry a few lines of it, which hide what changed.

    What has to keep its layout is left out where oxfmt looks for that, in `.prettierignore`.

    ## Options
    - `config`: an `.oxfmtrc.json` with the layout. Without it oxfmt goes by the one it finds next to the files or
      above them, by an `.editorconfig`, or does what it does by default.
    """
    projects = [Path(file).parent for file in repo.files if FORMATTER.search(file)]
    projects += [
        Path(file).parent
        for file in repo.matching(r"(^|/)vite\.config\.[cm]?[jt]s$")
        if re.search(r"""(?:^|[{,])\s*["']?fmt["']?\s*[:,}]""", repo.text(file), re.MULTILINE)
    ]
    projects += [
        Path(file).parent for file in repo.matching(r"(^|/)package\.json$") if "prettier" in mapping(repo.yaml(file))
    ]
    files = [
        file
        for file in repo.files
        if file.endswith((".md", ".json", ".jsonc", ".yml", ".yaml", ".toml"))
        and not any(Path(file).is_relative_to(project) for project in projects)
    ]
    if not files:
        return
    if not shutil.which("npx"):
        raise Stop("oxfmt needs npx: install Node.js")
    done = run(*OXFMT, *layout(config), "--list-different", *files, expect=(0, 1, 2))
    # With nothing to do it prints how long that took instead of files.
    different = set(done.stdout.splitlines()).intersection(files)
    broken = OXFMT_ERROR.findall(done.stderr)
    # npx fails like oxfmt does when it finds something.
    if done.returncode and not different and not broken:
        raise Stop(f"oxfmt failed: {done.stderr.strip()}")
    for file in different:
        yield Diagnostic("Not formatted", file, fixable=True)
    for message, file, line, column in broken:
        yield Diagnostic(message, file, int(line), int(column))


@oxfmt.fixed_by
def format_documents(repo: Repository, found: list[Diagnostic], config: Path | None = None) -> None:
    run(*OXFMT, *layout(config), *(each.file for each in found))


@dataclass(frozen=True)
class Mention:
    """A path that a document names, in a link or in backticks."""

    file: str
    line: int
    column: int
    text: str
    link: bool
    # What it can mean, and the files and folders of these that are there.
    meanings: tuple[str, ...]
    there: frozenset[str]


def resolve(*parts: str) -> str:
    return os.path.normpath(os.path.join(*parts))


@cache
def mentions(repo: Repository) -> list[Mention]:
    found = []
    for file in repo.written:
        if not file.endswith(".md"):
            continue
        folders = [str(folder) for folder in PurePosixPath(file).parents]
        for number, line in enumerate(prose(repo.text(file)), 1):
            for link in LINK.finditer(CODE.sub(lambda code: " " * len(code[0]), line)):
                group = link.lastindex or 1
                target = unquote(re.split(r"[#?]", link[group])[0])
                if re.match(r"[a-z][a-z0-9+.-]*:|/", target) or not re.search(r"[./]", target):
                    continue
                meaning = resolve(folders[0], target)
                # Above the repository are GitHub's own pages: ../../issues.
                if not meaning.startswith(".."):
                    there = repo.paths.intersection([meaning, f"{meaning}.md", f"{meaning}.mdx"])
                    column = link.start(group) + 1
                    found.append(Mention(file, number, column, link[group], True, (meaning,), frozenset(there)))
            for code in CODE.finditer(line):
                name = re.sub(r":\d+$", "", code[1])
                if PATH.fullmatch(name) and "/" in name and "..." not in name:
                    # From the document, from the root, or from a folder that the text is about.
                    meanings = tuple(resolve(folder, name) for folder in folders)
                    there = repo.paths.intersection(meanings) or repo.endings.get(resolve(name), set())
                    found.append(Mention(file, number, code.start(1) + 1, name, False, meanings, frozenset(there)))
    return found


def looks_like_a_path(repo: Repository, mention: Mention) -> bool:
    """Whether a name in backticks has to be a path: its first folder is there, and its end says file or folder."""
    first, _, rest = mention.text.removeprefix("./").partition("/")
    folders = PurePosixPath(mention.file).parents
    there = any(resolve(str(folder), first) in repo.paths for folder in folders)
    return there and re.search(r"/$|\.[A-Za-z]\w*$|(^|/)[A-Z]\w+file$", rest) is not None


@rule
def broken_path(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that the files and folders a Markdown document names are there. It looks at links, and at names in
    backticks that start with a folder of the repository. Files that git ignores are fine, and so is what a decision
    record or a changelog has in backticks, because it was there at the time.

    ## Why is this bad?
    The document sends its reader to a file that was moved or deleted. An agent that reads it looks for it, or makes
    a new one there.

    ## Example
    ```markdown
    The rules are in [`docs/rules.md`](docs/rules.md), and `scripts/lint.sh` runs them.
    ```

    A file in another repository begins with the name of that one: `other/scripts/lint.sh`.
    """
    missing = [
        mention
        for mention in mentions(repo)
        if not mention.there
        and (mention.link or (looks_like_a_path(repo, mention) and not RECORD.search(mention.file)))
    ]
    ignored = repo.ignored(meaning for mention in missing for meaning in mention.meanings)
    for mention in missing:
        if not ignored.intersection(mention.meanings):
            yield Diagnostic(
                f"`{mention.text}` is not there",
                mention.file,
                mention.line,
                mention.column,
                len(mention.text),
                "Name the file that took its place, or take it out. One in another repository begins with the name of "
                "that one.",
            )


@optional_rule
def orphan_readme(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that some other document leads to the `README.md` of every folder.

    ## Why is this bad?
    Nobody who starts at the root finds it, so it is not read, and then not kept up to date.
    """
    named = {(path, mention.file) for mention in mentions(repo) for path in mention.there}
    for file in repo.matching(r"/README\.md$"):
        # GitHub shows this one on the front page.
        if file != ".github/README.md" and not any(
            path in (file, os.path.dirname(file)) and by != file for path, by in named
        ):
            yield Diagnostic("No other document leads here", file, help="Link to it from the README of a folder above.")


@rule
def outdated_workflow_list(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that the README of `.github/workflows`, where there is one, names every workflow, and lists none that is
    gone.

    ## Why is this bad?
    Who reads the list takes it for complete.
    """
    readme = ".github/workflows/README.md"
    if text := repo.text(readme):
        named = re.findall(r"[\w.-]+\.ya?ml", text)
        for file in repo.matching(WORKFLOW):
            if (name := file.rpartition("/")[2]) not in named:
                yield Diagnostic(f"`{name}` is not in the list", readme, help=f"Add what `{file}` is for.")
        for number, line in enumerate(text.split("\n"), 1):
            if (listed := LISTED.match(line)) and listed[1] not in repo.endings:
                message = f"`{listed[1]}` is in the list, but not there"
                yield Diagnostic(message, readme, number, listed.start(1) + 1, len(listed[1]), "Take it out.")


@rule
def misnamed_adr(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks the names of the decision records in `docs/adr/`. They are `NNNN-<slug>.md`, numbered one after another.

    ## Why is this bad?
    Two branches that each add a record take the same number, and from then on "ADR 12" can mean either.
    """
    expected = 1
    for file in repo.matching(r"^docs/adr/(?!README\.md$|.*template).*\.md$"):
        if not (named := ADR.fullmatch(file)):
            yield Diagnostic("Not called `NNNN-<slug>.md`", file, help="With a slug in lower case and hyphens.")
            continue
        if int(named[1]) != expected:
            yield Diagnostic(f"Numbered {named[1]}, expected {expected:04}", file, help="Give it the next free number.")
        expected = int(named[1]) + 1


@rule
def outdated_adr_list(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that a list of the decision records has all of them, and none that is gone. It looks at `README.md` and
    `docs/adr/README.md`.

    ## Why is this bad?
    Who reads the list takes it for complete, and decides again what is already decided.
    """
    numbers = [named[1] for file in repo.files if (named := ADR.fullmatch(file))]
    for readme in ("README.md", "docs/adr/README.md"):
        lines = [list(re.finditer(r"\b\d{4}\b", line)) for line in prose(repo.text(readme))]
        listed = {found[0] for line in lines for found in line}
        if listed.intersection(numbers):
            for number in numbers:
                if number not in listed:
                    yield Diagnostic(f"ADR {number} is not in the list", readme, help="Add its number and title.")
        for at, line in enumerate(lines, 1):
            # Two of them make a line a list. Elsewhere such a number can be anything.
            if len({found[0] for found in line}.intersection(numbers)) > 1:
                for found in line:
                    if found[0].startswith("0") and found[0] not in numbers:
                        message = f"ADR {found[0]} is in the list, but not there"
                        yield Diagnostic(message, readme, at, found.start() + 1, 4, "Take it out.")
