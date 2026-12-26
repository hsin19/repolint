"""What a rule finds, and how it is shown. The formats are ruff's."""

import unicodedata
from collections.abc import Callable
from dataclasses import dataclass

# As much of a line as fits next to its number. In documents a line can be a whole paragraph.
ROOM = 110


@dataclass(frozen=True)
class Diagnostic:
    message: str
    file: str
    # Counted from 1. Without a line it is about the whole file.
    line: int = 0
    column: int = 1
    width: int = 1
    help: str = ""
    fixable: bool = False
    rule: str = ""

    @property
    def place(self) -> str:
        return f"{self.file}:{self.line}:{self.column}" if self.line else self.file

    @property
    def order(self) -> tuple[str, int, int, str, str]:
        return self.file, self.line, self.column, self.rule, self.message


def cells(text: str) -> int:
    """How wide a text is in a terminal, where Chinese takes twice the room."""
    return sum(2 if unicodedata.east_asian_width(each) in "WF" else 1 for each in text)


def concise(found: Diagnostic, line: str) -> str:
    return f"{found.place}: {found.rule}: {'[*] ' * found.fixable}{found.message}"


def full(found: Diagnostic, line: str) -> str:
    said = [f"{found.rule}: {'[*] ' * found.fixable}{found.message}"]
    if not found.line:
        said.append(f" --> {found.place}")
    else:
        gutter = " " * len(str(found.line))
        start = found.column - 1
        end = max(start + 1, min(start + found.width, len(line)))
        first, last = 0, len(line)
        # Cuts a long line on both sides, so that what is marked stays in sight.
        if cells(line) > ROOM:
            first, last = start, end
            while first and cells(line[first:start]) < ROOM // 3:
                first -= 1
            while last < len(line) and cells(line[first:last]) < ROOM:
                last += 1
        before = "…" * (first > 0) + line[first:start]
        shown = before + line[start:last] + "…" * (last < len(line))
        said += [
            f"{gutter}--> {found.place}",
            f"{gutter} |",
            f"{found.line} | {shown}".rstrip().replace("\t", " "),
            f"{gutter} | {' ' * cells(before)}{'^' * max(1, cells(line[start:end]))}",
            f"{gutter} |",
        ]
    if found.help:
        said.append(f"help: {found.help}")
    return "\n".join(said) + "\n"


def github(found: Diagnostic, line: str) -> str:
    """A workflow command, which GitHub shows next to the line in the pull request."""

    def data(text: str) -> str:
        return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")

    def option(text: str) -> str:
        return data(text).replace(":", "%3A").replace(",", "%2C")

    where = f"file={option(found.file)}"
    if found.line:
        end = found.column + found.width - 1
        where += f",line={found.line},col={found.column},endLine={found.line},endColumn={end}"
    said = f"{found.place}: {found.rule}: {found.message}" + (f"\n  help: {found.help}" if found.help else "")
    return f"::error title={option(f'repolint ({found.rule})')},{where}::{data(said)}"


FORMATS: dict[str, Callable[[Diagnostic, str], str]] = {"full": full, "concise": concise, "github": github}
