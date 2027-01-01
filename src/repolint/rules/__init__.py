"""The rules. Importing one adds it to `repolint.rule.RULES`, in this order."""

from repolint.rules import (
    commands,
    dependabot,
    documents,
    language,
    python,
    shared,
    shell,
    suppressions,
    versions,
    workflows,
)

__all__ = [
    "commands",
    "dependabot",
    "documents",
    "language",
    "python",
    "shared",
    "shell",
    "suppressions",
    "versions",
    "workflows",
]
