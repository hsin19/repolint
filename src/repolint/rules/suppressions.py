"""Places where a check is told to look away."""

import re
from collections.abc import Iterator

from repolint.diagnostic import Diagnostic
from repolint.repository import Repository
from repolint.rule import rule
from repolint.settings import own_file

NAMES = r"[\w@/-]+(?:, ?[\w@/-]+)*"
SUPPRESSION = re.compile(
    "|".join(
        [
            r"# ?noqa(?:: ?[A-Z]+\d+(?:, ?[A-Z]+\d+)*)?",
            r"# ?type: ignore(?:\[[^\]]*\])?",
            r"# ?pyright: ignore(?:\[[^\]]*\])?",
            r"# ?ruff: (?:file-)?ignore\[[^\]]*\]",
            r"# ?shellcheck disable=[\w,-]+",
            rf"(?://|/\*|<!--) ?(?:eslint|oxlint)-disable(?:-next-line|-line)?(?: {NAMES})?",
            r"// ?@ts-(?:ignore|expect-error|nocheck)",
            r"// ?nolint(?::[\w,-]+)?",
            r"#pragma warning disable(?: [\w, ]+)?",
            r"(?:#|//|/\*|<!--|--|;) ?repolint: (?:file-)?ignore\[[^\]]*\]",
        ]
    )
)
# A comment that says something, or the end of a longer one. Not the first line of a script.
COMMENT = re.compile(r"\s*(?:(?:#(?!!)|//|/\*|<!--|\*|--|;).*\w{2}|(?:\*/|-->)$)")
WHY = "Say after it, or on the line above, why the check is wrong here. Without a reason nobody dares to remove it."


def settings_without_reason(repo: Repository) -> Iterator[Diagnostic]:
    """The exceptions in repolint.toml: each needs a comment above it or in it."""
    file = own_file(repo)
    lines = repo.text(file).split("\n")
    table = ""
    for number, line in enumerate(lines):
        if header := re.match(r"\s*\[\s*(.+?)\s*\]", line):
            table = header[1]
        exception = r"(ignore|per-file-ignores)" if not table else r"""([\w-]+|"[^"]+"|'[^']+')"""
        if table not in ("", "per-file-ignores") or not re.match(rf"\s*{exception}\s*=", line):
            continue
        end = next((n for n in range(number, len(lines)) if "]" in lines[n]), number)
        above = lines[number - 1] if number else ""
        if not COMMENT.match(above) and not any("#" in each for each in lines[number : end + 1]):
            yield Diagnostic("An exception without a reason", file, number + 1, 1, len(line), WHY)


@rule
def unexplained_suppression(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that a comment that switches a check off says why. The reason is in the same line or the one above. It
    knows the comments of ruff, mypy, pyright, ShellCheck, ESLint, Oxlint, TypeScript, golangci-lint, C# and
    repolint, and the exceptions in `repolint.toml`.

    ## Why is this bad?
    Nobody can tell whether the reason still holds, so the exception stays for good.

    ## Example
    ```python
    import plugins  # noqa: F401
    ```

    Use instead:
    ```python
    import plugins  # noqa: F401 -- importing it registers them
    ```
    """
    yield from settings_without_reason(repo)
    for file in repo.written:
        if file.endswith(".md"):
            continue
        lines = repo.text(file).split("\n")
        for number, line in enumerate(lines):
            for found in SUPPRESSION.finditer(line):
                reason = re.search(r"\w{2,}", line[found.end() :])
                above = lines[number - 1] if number else ""
                if not reason and not (COMMENT.match(above) and not SUPPRESSION.search(above)):
                    column = found.start() + 1
                    yield Diagnostic("An exception without a reason", file, number + 1, column, len(found[0]), WHY)


@rule
def unused_suppression(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that what `repolint.toml` and `repolint: ignore[...]` comments leave out is still found.

    ## Why is this bad?
    An exception that outlives its reason hides the next mistake in the same place.
    """
    # Known only once the other rules are done: repolint.suppression finds them.
    return iter(())
