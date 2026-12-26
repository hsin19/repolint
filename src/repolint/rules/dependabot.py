"""Dependabot, in a repository that merges its updates by itself.

`hsin19/actions` has the workflow that does it: it leaves the groups alone whose name ends in `-manual`.
"""

from collections.abc import Iterator
from fnmatch import fnmatchcase
from typing import Any

from repolint.diagnostic import Diagnostic
from repolint.parse import mapping, sequence, text_of
from repolint.repository import Repository
from repolint.rule import optional_rule
from repolint.rules.workflows import WORKFLOW, on_pull_request, uses

FILE = ".github/dependabot.yml"
VERSION, SECURITY = "version-updates", "security-updates"


def updates(repo: Repository) -> list[dict[Any, Any]]:
    """What Dependabot updates here, when that is merged without anyone looking at it."""
    merged = any("dependabot-automerge" in used for file in repo.matching(WORKFLOW) for used in uses(repo, file))
    return [mapping(each) for each in sequence(mapping(repo.yaml(FILE)).get("updates"))] if merged else []


def group_of(update: dict[Any, Any], name: str, kind: str) -> str:
    """The group that an update of `name` ends up in: the first that takes it."""

    def names(group: dict[Any, Any], key: str) -> bool:
        return any(fnmatchcase(name, text_of(pattern)) for pattern in sequence(group.get(key)))

    for title, said in mapping(update.get("groups")).items():
        group = mapping(said)
        takes = names(group, "patterns") or "patterns" not in group
        if group.get("applies-to", VERSION) == kind and takes and not names(group, "exclude-patterns"):
            return str(title)
    return ""


@optional_rule
def untested_automerge(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that an update of an action that no pull request runs is not merged unseen. It has to be in a group of
    `.github/dependabot.yml` whose name ends in `-manual`, for version updates and for security updates. Only where
    `hsin19/actions` merges the updates.

    ## Why is this bad?
    The checks of a pull request say nothing about an action that only the deployment runs. They are green whatever
    the update breaks, and it is merged on its own.

    ## Example
    ```yaml
    groups:
      deploy-actions-manual:
        patterns: ["actions/deploy-pages"]
      deploy-actions-security-manual:
        applies-to: security-updates
        patterns: ["actions/deploy-pages"]
    ```
    """
    actions = next((each for each in updates(repo) if each.get("package-ecosystem") == "github-actions"), None)
    if actions is None:
        return
    reached = on_pull_request(repo)
    tested = {used.partition("@")[0] for file in reached for used in uses(repo, file)}
    for file in repo.matching(WORKFLOW):
        for used in uses(repo, file):
            name = used.partition("@")[0]
            if name in tested or used.startswith("./"):
                continue
            tested.add(name)
            if loose := [kind for kind in (VERSION, SECURITY) if not group_of(actions, name, kind).endswith("-manual")]:
                yield Diagnostic(
                    f"No pull request runs `{name}`, but its {' and '.join(loose).replace('-', ' ')} are merged unseen",
                    file,
                    used.line,
                    used.column,
                    len(name),
                    f"A green pull request says nothing about it. Put it in a group of {FILE} whose name ends in "
                    f"`-manual`, one for each kind (`applies-to: {SECURITY}`).",
                )


@optional_rule
def automerged_security_update(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that what a `-manual` group holds back is held back for security updates too. Only where `hsin19/actions`
    merges the updates.

    ## Why is this bad?
    A group is about version updates unless it says otherwise. A security update of the same dependency comes on its
    own, in no such group, and is merged like any other.

    ## Example
    ```yaml
    groups:
      database-manual:
        patterns: ["postgres"]
      database-security-manual:
        applies-to: security-updates
        patterns: ["postgres"]
    ```
    """
    for update in updates(repo):
        # Dependabot has no security updates for images.
        if str(update.get("package-ecosystem", "")).startswith("docker"):
            continue
        for title, said in mapping(update.get("groups")).items():
            group = mapping(said)
            if not title.endswith("-manual") or group.get("applies-to", VERSION) != VERSION:
                continue
            for pattern in map(text_of, sequence(group.get("patterns")) or [title]):
                if not group_of(update, pattern, SECURITY).endswith("-manual"):
                    what = f" of `{pattern}`" if "patterns" in group else ""
                    yield Diagnostic(
                        f"`{title}` holds back version updates{what}, but not security updates",
                        FILE,
                        pattern.line,
                        pattern.column,
                        len(pattern),
                        "A group is about version updates unless it says otherwise, so these are merged unseen. Add "
                        f"one with `applies-to: {SECURITY}` and the same patterns, whose name ends in `-manual` too.",
                    )
