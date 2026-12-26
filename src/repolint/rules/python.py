"""Python scripts that belong to no project. A project lints its own."""

import json
import os
from collections.abc import Iterator
from pathlib import Path

from repolint.diagnostic import Diagnostic
from repolint.repository import Repository, Stop, run
from repolint.rule import rule
from repolint.rules.shared import REQUIRED, tools

SETTINGS = ("--quiet", "--output-format=json", "--config", str(REQUIRED / "pyproject.toml"))


def scripts(repo: Repository) -> list[str]:
    configured = [Path(file).parent for file in repo.matching(r"(^|/)\.?ruff\.toml$")]
    configured += [Path(file).parent for file in repo.matching(r"(^|/)pyproject\.toml$") if "ruff" in tools(repo, file)]
    return [
        file
        for file in repo.files
        if file.endswith(".py") and not any(Path(file).is_relative_to(project) for project in configured)
    ]


def ask(*command: str) -> Iterator[Diagnostic]:
    # 2 is for a script that is no Python, and for when ruff itself fails.
    done = run(*command, expect=(0, 1, 2))
    if not done.stdout:
        raise Stop(f"ruff failed: {done.stderr.strip()}")
    for each in json.loads(done.stdout):
        start, end = each["location"], each["end_location"]
        yield Diagnostic(
            f"{each['code']} {each['message']}",
            os.path.relpath(each["filename"]),
            start["row"],
            start["column"],
            end["column"] - start["column"] if start["row"] == end["row"] else 1,
            each.get("url") or "",
            bool(each.get("fix")),
        )


@rule
def ruff(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Runs [ruff](https://docs.astral.sh/ruff/) on Python scripts that belong to no project. A project that configures
    ruff lints its own.

    ## Why is this bad?
    A single script next to the code of another language is easily one that no linter looks at.

    What ruff gets wrong is left out where it looks for that, with a `# noqa` comment.
    """
    if files := scripts(repo):
        yield from ask("ruff", "check", *SETTINGS, *files)


@ruff.fixed_by
def fix_scripts(repo: Repository, found: list[Diagnostic]) -> None:
    run("ruff", "check", *SETTINGS, "--fix", *{each.file for each in found})


@rule
def ruff_format(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks the layout of Python scripts that belong to no project. A project that configures ruff formats its own.

    ## Why is this bad?
    When layout is not decided once, every change can carry a few lines of it, which hide what changed.
    """
    if files := scripts(repo):
        for each in ask("ruff", "format", "--check", *SETTINGS, *files):
            # The linter reports a script that is no Python.
            if each.message.startswith("unformatted "):
                yield Diagnostic("Not formatted", each.file, fixable=True)


@ruff_format.fixed_by
def format_scripts(repo: Repository, found: list[Diagnostic]) -> None:
    run("ruff", "format", "--quiet", *SETTINGS[2:], *(each.file for each in found))
