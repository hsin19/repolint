"""How a rule is written: a function that yields what it finds, with a docstring that explains it."""

import inspect
from collections.abc import Callable, Iterable

from repolint.diagnostic import Diagnostic
from repolint.repository import Repository

type Check = Callable[[Repository], Iterable[Diagnostic]]
type Fix = Callable[[Repository, list[Diagnostic]], None]


class Rule:
    def __init__(self, check: Check) -> None:
        self.name = check.__name__.replace("_", "-")
        self.check = check
        self.fix: Fix | None = None
        self.explanation = inspect.cleandoc(check.__doc__ or "")

    @property
    def summary(self) -> str:
        """What it does, in a sentence."""
        what = self.explanation.partition("## What it does\n")[2].partition("\n\n")[0]
        return " ".join(what.split()).partition(". ")[0].rstrip(".")

    def fixed_by(self, fix: Fix) -> Fix:
        """A decorator for the function that repairs what the rule finds."""
        self.fix = fix
        return fix


RULES: dict[str, Rule] = {}


def rule(check: Check) -> Rule:
    """A decorator. The rule has the name of the function: `unpinned_action` is `unpinned-action`."""
    made = Rule(check)
    RULES[made.name] = made
    return made
