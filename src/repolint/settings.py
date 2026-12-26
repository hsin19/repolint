"""What repolint.toml says: which rules are on, what they are told, and what is left out."""

import os
import re
import tomllib
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from inspect import Parameter
from pathlib import Path
from typing import Any

from repolint.parse import place
from repolint.repository import Repository, Stop
from repolint.rule import RULES, Folder
from repolint.suppression import Suppression

FILE = "repolint.toml"
# The second for a repository that has its root to itself, such as one of dotfiles.
PLACES = (FILE, f".github/{FILE}")
KEYS = ("extend", "select", "extend-select", "ignore", "per-file-ignores")
# Those that `extend` knows by name.
STANDARDS = Path(__file__).parent / "standards"
# For what a rule takes, how TOML has it and what to call that.
FORMS: dict[Any, tuple[Any, str]] = {
    str: (str, "a string"),
    Sequence[str]: (list, "a list of strings"),
    dict[str, str]: (dict, "a table of strings"),
    Folder: (str, "a path"),
    Path | None: (str, "a path"),
}
# What has to be there, for those that take a path.
THERE: dict[Any, tuple[str, Callable[[Path], bool]]] = {
    Folder: ("folder", Path.is_dir),
    Path | None: ("file", Path.is_file),
}
# A string in TOML, where a `#` is no comment.
STRING = r""""(?:\\.|[^"\\])*"|'[^']*'"""


@dataclass
class Settings:
    rules: set[str]
    options: dict[str, dict[str, Any]] = field(default_factory=dict)
    suppressions: list[Suppression] = field(default_factory=list)


def own_file(repo: Repository) -> str:
    """The repolint.toml of the repository, if there is one."""
    there = [file for file in PLACES if repo.text(file)]
    if len(there) > 1:
        raise Stop(f"there are two, {' and '.join(there)}: keep one")
    return "".join(there)


def shown(path: Path) -> str:
    """How to name a file to someone who has to change it. A standard that comes with repolint is changed there."""
    if path.is_relative_to(STANDARDS):
        return f"src/repolint/{path.relative_to(STANDARDS.parent)} in hsin19/repolint"
    return os.path.relpath(path)


def known(names: Any, where: str) -> set[str]:
    if not isinstance(names, list):
        raise Stop(f"{where} has to be a list of rules")
    for name in names:
        if str(name) not in RULES:
            raise Stop(f"{where}: there is no rule `{name}`; `repolint rule` lists them all")
    return set(names)


def extended(name: Any, folder: Path, where: str) -> Path:
    """The file that `extend` means: with a slash in it a path, as seen from the file that says it."""
    if not isinstance(name, str):
        raise Stop(f"{where}: extend has to be a string")
    file = (folder if "/" in name else STANDARDS) / Path(name).expanduser()
    if file.is_dir():
        file /= FILE
    if file.is_file():
        return file
    if "/" in name:
        raise Stop(f"{where}: extend: there is no {os.path.relpath(file)}")
    brought = ", ".join(sorted(path.parent.name for path in STANDARDS.glob(f"*/{FILE}")))
    raise Stop(f"{where}: extend: repolint brings no `{name}`, only {brought}. A path has a slash: ./{name}")


def told(value: Any, parameter: Parameter, folder: Path, where: str) -> Any:
    """What a file says for an option, as the rule takes it. A path is as seen from that file."""
    form, called = FORMS[parameter.annotation]
    strings = value.values() if isinstance(value, dict) else value if isinstance(value, list) else [value]
    if not isinstance(value, form) or not all(isinstance(each, str) for each in strings):
        raise Stop(f"{where} has to be {called}")
    if parameter.annotation not in THERE:
        return value
    path = folder / Path(value).expanduser()
    what, there = THERE[parameter.annotation]
    if not there(path):
        raise Stop(f"{where}: there is no {what} {os.path.relpath(path)}")
    return path


def read(file: Path, text: str, above: tuple[Path, ...] = ()) -> Settings:
    """What a repolint.toml says, on top of the one that it extends."""
    name = shown(file)
    if file.resolve() in above:
        raise Stop(f"{name} extends itself")
    try:
        said = tomllib.loads(text)
    except tomllib.TOMLDecodeError as broken:
        raise Stop(f"{name} is not valid: {broken}") from None

    settings = Settings({each.name for each in RULES.values() if each.default})
    if "extend" in said:
        base = extended(said.pop("extend"), file.parent, name)
        settings = read(base, base.read_text(encoding="utf-8"), (*above, file.resolve()))
        # That one repository has no use for them does not make them wrong.
        settings.suppressions = [replace(each, inherited=True) for each in settings.suppressions]
    if "select" in said:
        settings.rules = known(said.pop("select"), f"{name}: select")
    settings.rules |= known(said.pop("extend-select", []), f"{name}: extend-select")
    settings.rules -= known(said.pop("ignore", []), f"{name}: ignore")

    ignores = said.pop("per-file-ignores", {})
    if not isinstance(ignores, dict):
        raise Stop(f"{name}: per-file-ignores has to be a table, with a list of rules for each pattern")
    # Other tables can have the same names, and a comment too.
    bare = re.sub(rf"({STRING})|#[^\n]*", lambda each: each[1] or " " * len(each[0]), text)
    table = bare.find("per-file-ignores")
    for pattern, names in ignores.items():
        rules = sorted(known(names, f"{name}: `{pattern}`"))
        found = re.compile(rf"""[\s{{,.](["']?{re.escape(pattern)}["']?)\s*=""").search(bare, table)
        line, column = place(text, found.start(1)) if found else (0, 1)
        settings.suppressions.append(Suppression(name, line, column, len(found[1]) if found else 1, rules, pattern))

    # What is left is for the rules.
    for key, value in said.items():
        options = RULES[key].options if key in RULES else {}
        if not options:
            raise Stop(f"{name}: there is no setting `{key}`, only {', '.join(KEYS)} and what a rule has for options")
        if not isinstance(value, dict):
            raise Stop(f"{name}: `{key}` has to be a table, with {', '.join(options)}")
        for option, each in value.items():
            if option not in options:
                raise Stop(f"{name}: [{key}] has no option `{option}`, only {', '.join(options)}")
            settings.options.setdefault(key, {})[option] = told(
                each, options[option], file.parent, f"{name}: [{key}] {option}"
            )
    return settings


def read_settings(repo: Repository, select: list[str], ignore: list[str]) -> Settings:
    """What the repository says, and the command line on top of it."""
    file = own_file(repo)
    settings = read(Path(file), repo.text(file))
    settings.rules = (known(select, "--select") or settings.rules) - known(ignore, "--ignore")
    for name in sorted(settings.rules):
        for option, parameter in RULES[name].options.items():
            if parameter.default is Parameter.empty and option not in settings.options.get(name, {}):
                raise Stop(f"{name} needs `{option}`, under [{name}] in {file or FILE}")
    return settings
