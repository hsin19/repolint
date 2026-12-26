"""How a rule is written: a function that yields what it finds, with a docstring that explains it.

What repolint.toml can tell it are its parameters after the first. One without a default has to be told.
"""

import inspect
from collections.abc import Callable, Iterable
from pathlib import Path

from repolint.diagnostic import Diagnostic

# For an option that takes a folder. A `Path` is one of a file.
type Folder = Path
type Check = Callable[..., Iterable[Diagnostic]]
type Fix = Callable[..., None]


class Rule:
    def __init__(self, check: Check, default: bool) -> None:
        self.name = check.__name__.replace("_", "-")
        self.check = check
        self.fix: Fix | None = None
        # Whether it is on when nothing selects the rules.
        self.default = default
        self.explanation = inspect.cleandoc(check.__doc__ or "")
        self.options = dict(list(inspect.signature(check).parameters.items())[1:])

    @property
    def summary(self) -> str:
        """What it does, in a sentence."""
        what = self.explanation.partition("## What it does\n")[2].partition("\n\n")[0]
        return " ".join(what.split()).partition(". ")[0].rstrip(".")

    def fixed_by(self, fix: Fix) -> Fix:
        """A decorator for the function that repairs what the rule finds. It is told the same."""
        self.fix = fix
        return fix


RULES: dict[str, Rule] = {}


def add(made: Rule) -> Rule:
    RULES[made.name] = made
    return made


def rule(check: Check) -> Rule:
    """A decorator. The rule has the name of the function: `unpinned_action` is `unpinned-action`."""
    return add(Rule(check, default=True))


def optional_rule(check: Check) -> Rule:
    """The same for a rule about habits that not every repository has: off until repolint.toml selects it."""
    return add(Rule(check, default=False))
