"""What the repositories that share this standard have in common: whole files, and settings among their own."""

import json
import re
import shutil
import tomllib
from collections.abc import Iterator
from pathlib import Path, PurePosixPath
from typing import Any

from repolint.diagnostic import Diagnostic
from repolint.repository import Repository
from repolint.rule import rule
from repolint.rules.commands import command_file

HERE = Path(__file__).parent.parent
COPIED, REQUIRED = HERE / "copied", HERE / "required"
# A string, or a comment outside of one.
JSON_COMMENT = re.compile(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', re.DOTALL)


def tools(repo: Repository, pyproject: str) -> dict[str, Any]:
    try:
        settings: dict[str, Any] = tomllib.loads(repo.text(pyproject)).get("tool", {})
    except tomllib.TOMLDecodeError:
        return {}
    return settings


def tsconfig(text: str) -> dict[str, Any]:
    without_comments = JSON_COMMENT.sub(lambda match: match[1] or "", text)
    try:
        config: dict[str, Any] = json.loads(re.sub(r",(\s*[}\]])", r"\1", without_comments))
    except json.JSONDecodeError:
        return {}
    return config


def compiler_options(repo: Repository, file: PurePosixPath) -> dict[str, Any]:
    """What a tsconfig sets itself and through the files it extends, but not what a package brings."""
    config = tsconfig(repo.text(str(file)))
    extended = config.get("extends", [])
    options: dict[str, Any] = {}
    for name in [extended] if isinstance(extended, str) else extended:
        if name.startswith("."):
            options |= compiler_options(repo, file.parent / (name if name.endswith(".json") else f"{name}.json"))
    options |= config.get("compilerOptions", {})
    return options


def differences(required: dict[str, Any], actual: dict[str, Any], path: str = "") -> Iterator[str]:
    """What `actual` says differently, or not at all. What it says on top of that is its own business."""
    for key, value in required.items():
        name = f"{path}.{key}".lstrip(".")
        if isinstance(value, dict):
            yield from differences(value, actual.get(key, {}), name)
        elif isinstance(value, list):
            if missing := [each for each in value if each not in actual.get(key, [])]:
                yield f"`{name}` lacks {', '.join(missing)}"
        elif actual.get(key) != value:
            yield f"`{name}` has to be {json.dumps(value)}"


@rule
def drifted_file(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that the files repolint brings are the same in every repository that has them. They are `vite.shared.ts`,
    `eslint.shared.js`, and `.github/repolint`, which runs repolint outside of CI.

    ## Why is this bad?
    A copy that was changed on its own is overwritten with the next version, and until then its repository
    follows other rules than the rest.
    """
    for file in repo.files:
        original = COPIED / Path(file).name
        if original.is_file() and repo.text(file) != original.read_text():
            yield Diagnostic(
                "Not the copy that repolint brings",
                file,
                help="Change it in hsin19/repolint, for all of them. What only this repository needs goes in a file "
                "of its own, on top of it.",
                fixable=True,
            )


@drifted_file.fixed_by
def copy_files(repo: Repository, found: list[Diagnostic]) -> None:
    for each in found:
        shutil.copyfile(COPIED / Path(each.file).name, each.file)


@rule
def drifted_setting(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that ruff, mypy and the TypeScript compiler have the settings the repositories agreed on. A project may
    have more. Only for a repository that runs its checks with `repolint run`.

    ## Why is this bad?
    The same code passes in one repository and fails in the next.
    """
    if not command_file(repo):
        return
    help = "The repositories agreed on it. Change it in hsin19/repolint, for all of them."
    python = tools(repo, str(REQUIRED / "pyproject.toml"))
    for file in repo.matching(r"(^|/)pyproject\.toml$"):
        configured = tools(repo, file)
        required = {tool: settings for tool, settings in python.items() if tool in configured}
        for difference in differences(required, configured):
            yield Diagnostic(difference, file, help=help)
    typescript = tsconfig((REQUIRED / "tsconfig.json").read_text())["compilerOptions"]
    for file in repo.matching(r"(^|/)tsconfig[^/]*\.json$"):
        if "compilerOptions" in tsconfig(repo.text(file)):
            for difference in differences(typescript, compiler_options(repo, PurePosixPath(file))):
                yield Diagnostic(difference, file, help=help)
