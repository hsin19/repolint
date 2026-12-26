"""What the repositories that extend the same standard have in common: whole files, and settings among their own."""

import json
import os
import re
import shutil
import tomllib
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from repolint.diagnostic import Diagnostic
from repolint.parse import mapping, sequence
from repolint.repository import Repository
from repolint.rule import Folder, optional_rule
from repolint.settings import shown

# A string, or a comment outside of one.
JSON_COMMENT = re.compile(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', re.DOTALL)


def tools(repo: Repository, pyproject: str) -> dict[str, Any]:
    try:
        return mapping(tomllib.loads(repo.text(pyproject)).get("tool"))
    except tomllib.TOMLDecodeError:
        return {}


def tsconfig(text: str) -> dict[str, Any]:
    without_comments = JSON_COMMENT.sub(lambda match: match[1] or "", text)
    try:
        return mapping(json.loads(re.sub(r",(\s*[}\]])", r"\1", without_comments)))
    except json.JSONDecodeError:
        return {}


def compiler_options(repo: Repository, file: str, above: tuple[str, ...] = ()) -> dict[str, Any]:
    """What a tsconfig sets itself and through the files it extends, but not what a package brings."""
    if file in above:
        # One that extends itself is for the compiler to report.
        return {}
    config = tsconfig(repo.text(file))
    extended = config.get("extends")
    options: dict[str, Any] = {}
    for name in map(str, extended if isinstance(extended, list) else [extended]):
        if name.startswith("."):
            base = os.path.join(os.path.dirname(file), name if name.endswith(".json") else f"{name}.json")
            options |= compiler_options(repo, os.path.normpath(base), (*above, file))
    return options | mapping(config.get("compilerOptions"))


def copies(repo: Repository, originals: Folder) -> dict[str, Path]:
    """The files that have an original: one in the same place, or at the top of the folder for that name anywhere."""
    there = {path.relative_to(originals).as_posix(): path for path in originals.rglob("*") if path.is_file()}
    return {
        file: there.get(file) or there[Path(file).name] for file in repo.files if {file, Path(file).name} & set(there)
    }


def differences(required: dict[str, Any], actual: dict[str, Any], path: str = "") -> Iterator[str]:
    """What `actual` says differently, or not at all. What it says on top of that is its own business."""
    for key, value in required.items():
        name = f"{path}.{key}".lstrip(".")
        if isinstance(value, dict):
            yield from differences(value, mapping(actual.get(key)), name)
        elif isinstance(value, list):
            if missing := [each for each in value if each not in sequence(actual.get(key))]:
                yield f"`{name}` lacks {', '.join(missing)}"
        elif actual.get(key) != value:
            yield f"`{name}` has to be {json.dumps(value)}"


@optional_rule
def drifted_file(repo: Repository, originals: Folder) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that a file which several repositories share is the same as its original.

    ## Why is this bad?
    A copy that was changed on its own is overwritten with the next version, and until then its repository
    follows other rules than the rest.

    ## Options
    - `originals`: the folder that has them. One at the top of it is for every file of that name, such as a config
      that each package has. One in a folder of its own is for that place in the repository.
    """
    for file, original in copies(repo, originals).items():
        if repo.text(file) != original.read_text(encoding="utf-8"):
            yield Diagnostic(
                "Not the same as the original",
                file,
                help=f"Change {shown(original)}, for all that have a copy. What only this repository needs goes in a "
                "file of its own, on top of it.",
                fixable=True,
            )


@drifted_file.fixed_by
def copy_files(repo: Repository, found: list[Diagnostic], originals: Folder) -> None:
    there = copies(repo, originals)
    for each in found:
        shutil.copyfile(there[each.file], each.file)
        if there[each.file].read_text(encoding="utf-8").startswith("#!"):
            Path(each.file).chmod(0o755)


@optional_rule
def drifted_setting(repo: Repository, required: Folder) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that ruff, mypy and the TypeScript compiler have the settings that several repositories agreed on. A
    project may have more.

    ## Why is this bad?
    The same code passes in one repository and fails in the next.

    ## Options
    - `required`: the folder with the settings, those of a `[tool.*]` table in a `pyproject.toml` and those of the
      compiler in a `tsconfig.json`. A project that does not have such a table is left alone.
    """
    python, typescript = required / "pyproject.toml", required / "tsconfig.json"
    settings = tools(repo, str(python))
    for file in repo.matching(r"(^|/)pyproject\.toml$"):
        configured = tools(repo, file)
        for difference in differences({name: settings[name] for name in settings if name in configured}, configured):
            yield Diagnostic(difference, file, help=f"To change it for all of them, change {shown(python)}.")
    options = mapping(tsconfig(repo.text(str(typescript))).get("compilerOptions"))
    for file in repo.matching(r"(^|/)tsconfig[^/]*\.json$"):
        if "compilerOptions" in tsconfig(repo.text(file)):
            for difference in differences(options, compiler_options(repo, file)):
                yield Diagnostic(difference, file, help=f"To change it for all of them, change {shown(typescript)}.")
