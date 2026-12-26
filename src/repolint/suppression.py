"""What a repository leaves out: in repolint.toml, or in a comment next to what a rule finds."""

import re
import tomllib
from collections.abc import Iterator
from dataclasses import dataclass, field, replace
from fnmatch import fnmatchcase
from glob import escape
from typing import Any

from repolint.diagnostic import Diagnostic
from repolint.parse import mapping, place, prose
from repolint.repository import Repository, Stop
from repolint.rule import RULES

FILE = "repolint.toml"
SETTINGS = ("select", "ignore", "per-file-ignores")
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

    def covers(self, found: Diagnostic) -> bool:
        return (
            found.rule in self.rules
            and fnmatchcase(found.file, self.pattern)
            and (self.target is None or self.target == found.line)
        )


@dataclass
class Settings:
    """What repolint.toml says, put together with the command line, which wins."""

    rules: list[str]
    suppressions: list[Suppression]


def known(names: Any, where: str) -> set[str]:
    if not isinstance(names, list):
        raise Stop(f"{where} has to be a list of rules")
    for name in names:
        if str(name) not in RULES:
            raise Stop(f"{where}: there is no rule `{name}`; `repolint rule` lists them all")
    return set(names)


def read_settings(repo: Repository, select: list[str], ignore: list[str]) -> Settings:
    text = repo.text(FILE)
    try:
        said = tomllib.loads(text)
    except tomllib.TOMLDecodeError as broken:
        raise Stop(f"{FILE} is not valid: {broken}") from None
    if unknown := [name for name in said if name not in SETTINGS]:
        raise Stop(f"{FILE}: there is no setting `{unknown[0]}`, only {', '.join(SETTINGS)}")

    chosen = known(said.get("select", list(RULES)), f"{FILE}: select") - known(
        said.get("ignore", []), f"{FILE}: ignore"
    )
    chosen = (known(select, "--select") or chosen) - known(ignore, "--ignore")
    suppressions = []
    ignores = said.get("per-file-ignores", {})
    if ignores != mapping(ignores):
        raise Stop(f"{FILE}: per-file-ignores has to be a table, with a list of rules for each pattern")
    for pattern, names in ignores.items():
        rules = sorted(known(names, f"{FILE}: `{pattern}`"))
        found = re.search(rf"""^\s*(["']?{re.escape(pattern)}["']?)\s*=""", text, re.MULTILINE)
        line, column = place(text, found.start(1)) if found else (0, 1)
        suppressions.append(Suppression(FILE, line, column, len(found[1]) if found else 1, rules, pattern))
    return Settings([name for name in RULES if name in chosen], suppressions)


def comments(repo: Repository) -> Iterator[Suppression]:
    for file in repo.written:
        text = repo.text(file)
        if "repolint: " not in text:
            continue
        # A document can show what such a comment looks like.
        lines = prose(text) if file.endswith(".md") else text.split("\n")
        for number, line in enumerate(lines, 1):
            if file.endswith(".md"):
                line = CODE.sub(lambda code: " " * len(code[0]), line)
            for found in COMMENT.finditer(line):
                rules = [name.strip() for name in found[3].split(",") if name.strip()]
                # Alone on its line, a comment is about the next one.
                target = None if found[2] else number + (not line[: found.start()].strip())
                column, width = found.start(1) + 1, len(found[1])
                yield Suppression(file, number, column, width, rules, escape(file), target)


def suppress(repo: Repository, settings: Settings, found: list[Diagnostic]) -> list[Diagnostic]:
    """What is left of the findings, and the suppressions that left nothing out."""
    suppressions = [*settings.suppressions, *comments(repo)]

    def left(findings: list[Diagnostic]) -> Iterator[Diagnostic]:
        for each in findings:
            covering = [suppression for suppression in suppressions if suppression.covers(each)]
            for suppression in covering:
                suppression.used.add(each.rule)
            if not covering:
                yield each

    kept = list(left(found))
    unused = []
    for each in suppressions if UNUSED in settings.rules else []:
        for name in each.rules:
            if name in each.used or name == UNUSED or (name in RULES and name not in settings.rules):
                continue
            message = f"`{name}` finds nothing here" if name in RULES else f"There is no rule `{name}`"
            unused.append(Diagnostic(message, each.file, each.line, each.column, each.width, "Remove it.", rule=UNUSED))
    return kept + [replace(each) for each in left(unused)]
