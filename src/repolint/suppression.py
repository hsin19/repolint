"""What a repository leaves out of what the rules find: in repolint.toml, or in a comment next to it."""

import re
from collections.abc import Iterator
from dataclasses import dataclass, field, replace
from fnmatch import fnmatchcase
from glob import escape

from repolint.diagnostic import Diagnostic
from repolint.parse import prose
from repolint.repository import Repository
from repolint.rule import RULES

UNUSED = "unused-suppression"
COMMENT = re.compile(r"(?:#|//|/\*|<!--|--|;)\s*(repolint: (file-)?ignore\[([^\]]*)\])")
CODE = re.compile(r"`[^`]*`")


@dataclass
class Suppression:
    file: str
    line: int
    column: int
    width: int
    rules: list[str]
    # What it covers: the files that match, and in them one line or all.
    pattern: str
    target: int | None = None
    used: set[str] = field(default_factory=set)
    # From a file that this repository extends.
    inherited: bool = False

    def covers(self, found: Diagnostic) -> bool:
        return (
            found.rule in self.rules
            and fnmatchcase(found.file, self.pattern)
            and (self.target is None or self.target == found.line)
        )


def lines_with_comments(repo: Repository, file: str) -> list[str]:
    """The lines of a file; of a document without the code, which can show what a comment looks like."""
    if not file.endswith(".md"):
        return repo.text(file).split("\n")
    return [CODE.sub(lambda code: " " * len(code[0]), line) for line in prose(repo.text(file))]


def comments(repo: Repository) -> Iterator[Suppression]:
    for file in repo.written:
        text = repo.text(file)
        if "repolint: " not in text:
            continue
        for number, line in enumerate(lines_with_comments(repo, file), 1):
            for found in COMMENT.finditer(line):
                rules = [name.strip() for name in found[3].split(",") if name.strip()]
                target = None if found[2] else number
                if target and not line[: found.start()].strip():
                    # Alone on its line, a comment is about the next one. In a document an empty one is in between.
                    below = enumerate(text.split("\n")[number:], number + 1)
                    target = next((each for each, said in below if said.strip()), number)
                column, width = found.start(1) + 1, len(found[1])
                yield Suppression(file, number, column, width, rules, escape(file), target)


def suppress(
    repo: Repository, rules: set[str], suppressions: list[Suppression], found: list[Diagnostic]
) -> list[Diagnostic]:
    """What is left of the findings of these rules, and the suppressions that left nothing out."""
    suppressions = [*suppressions, *comments(repo)]

    def left(findings: list[Diagnostic]) -> Iterator[Diagnostic]:
        for each in findings:
            covering = [suppression for suppression in suppressions if suppression.covers(each)]
            for suppression in covering:
                suppression.used.add(each.rule)
            if not covering:
                yield each

    kept = list(left(found))
    unused = []
    for each in suppressions if UNUSED in rules else []:
        for name in each.rules:
            if each.inherited or name in each.used or name == UNUSED or (name in RULES and name not in rules):
                continue
            message = f"`{name}` finds nothing here" if name in RULES else f"There is no rule `{name}`"
            unused.append(Diagnostic(message, each.file, each.line, each.column, each.width, "Remove it.", rule=UNUSED))
    return kept + [replace(each) for each in left(unused)]
