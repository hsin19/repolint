"""Places where a check is told to look away."""

import re
from collections.abc import Iterator

from repolint.diagnostic import Diagnostic
from repolint.repository import Repository
from repolint.rule import rule
from repolint.settings import own_file
from repolint.suppression import lines_with_comments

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
# In TOML, where a `#` or a `]` can be part of one.
STRING = re.compile(r""""(?:\\.|[^"\\])*"|'[^']*'""")
KEY = rf"(?:[\w-]+|{STRING.pattern})"
WHY = "Say after it, or on the line above, why the check is wrong here. Without a reason nobody dares to remove it."


def settings_without_reason(repo: Repository) -> Iterator[Diagnostic]:
    """The exceptions in repolint.toml: each needs a comment above it or in it."""
    file = own_file(repo)
    lines = repo.text(file).split("\n")
    bare = [STRING.sub("", line) for line in lines]
    table = ""
    for number, line in enumerate(lines):
        if header := re.match(r"\s*\[\s*(.+?)\s*\]", line):
            table = header[1]
        exception = KEY if table else rf"(?:ignore|per-file-ignores(?:\s*\.\s*{KEY})?)"
        if table not in ("", "per-file-ignores") or not re.match(rf"\s*{exception}\s*=", line):
            continue
        end = next((n for n in range(number, len(lines)) if "]" in bare[n]), number)
        above = lines[number - 1] if number else ""
        if not COMMENT.match(above) and not any(re.search(r"#.*\w{2}", each) for each in bare[number : end + 1]):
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
        # In a document, `#` begins a heading and `*` an item of a list.
        begins = ("<!--", "-->") if file.endswith(".md") else ("",)
        lines = lines_with_comments(repo, file)
        for number, line in enumerate(lines):
            above = lines[number - 1].lstrip() if number else ""
            explained = COMMENT.match(above) and above.startswith(begins) and not SUPPRESSION.search(above)
            for found in SUPPRESSION.finditer(line):
                reason = re.search(r"\w{2}", re.split(r"\*/|-->", line[found.end() :])[0])
                if found[0].startswith(begins) and not reason and not explained:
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
