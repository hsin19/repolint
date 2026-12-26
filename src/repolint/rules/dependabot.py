"""Dependabot, in a repository that merges its updates by itself."""

import re
from collections.abc import Iterator
from fnmatch import fnmatchcase
from pathlib import PurePosixPath
from typing import Any

from repolint.diagnostic import Diagnostic
from repolint.parse import mapping, sequence, text_of
from repolint.repository import Repository
from repolint.rule import optional_rule
from repolint.rules.workflows import ACTION, COMMIT, WORKFLOW, on_pull_request, uses

FILE = ".github/dependabot.yml"
VERSION, SECURITY = "version-updates", "security-updates"
# What Dependabot updates: not an image, and not an action of this repository.
ELSEWHERE = re.compile(r"([\w-][\w.-]*/[\w.-]+)(/[^@]+)?@.+")


def updates(repo: Repository, workflow: str) -> list[dict[Any, Any]]:
    """What Dependabot updates here, when that is merged without anyone looking at it."""
    used = [each.partition("@")[0] for file in repo.matching(WORKFLOW) for each in uses(repo, file)]
    merged = any(fnmatchcase(each, workflow) for each in used)
    return [mapping(each) for each in sequence(mapping(repo.yaml(FILE)).get("updates"))] if merged else []


def places(repo: Repository, update: dict[Any, Any]) -> list[str]:
    """The files in which it updates actions. The folder `/` stands for the workflows too."""
    folders = [text_of(each).strip("/") for each in sequence(update.get("directories")) or [update.get("directory")]]
    return [
        file
        for file in repo.matching(ACTION)
        if any(
            PurePosixPath(file).parent.match(folder) if folder else "/" not in file or re.search(WORKFLOW, file)
            for folder in folders
        )
    ]


def known_as(used: str) -> str:
    """What Dependabot calls it. A part of an action has a name of its own only when it goes by a commit."""
    if not (found := ELSEWHERE.fullmatch(used)):
        return ""
    repository, path = found[1], found[2] or ""
    return repository + path if COMMIT.search(used) or re.search(WORKFLOW, path[1:]) else repository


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
def untested_automerge(repo: Repository, workflow: str, manual: str) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that an update of an action that no pull request runs is not merged unseen. It has to be in a group of
    `.github/dependabot.yml` that is left to someone, for version updates and for security updates.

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

    ## Options
    - `workflow`: what merges the updates, as a pattern for what a workflow here `uses`: `*/dependabot-automerge.yml`.
      A repository without it is left alone.
    - `manual`: a pattern for the names of the groups that it leaves to someone: `*-manual`.
    """
    tested = {used.partition("@")[0] for file in on_pull_request(repo) for used in uses(repo, file)}
    for update in updates(repo, workflow):
        if update.get("package-ecosystem") != "github-actions":
            continue
        seen = set(tested)
        for file in places(repo, update):
            for used in uses(repo, file):
                action, name = used.partition("@")[0], known_as(used)
                if not name or action in seen:
                    continue
                seen.add(action)
                loose = [kind for kind in (VERSION, SECURITY) if not fnmatchcase(group_of(update, name, kind), manual)]
                if not loose:
                    continue
                kinds = " and ".join(loose).replace("-", " ")
                yield Diagnostic(
                    f"No pull request runs `{action}`, but its {kinds} are merged unseen",
                    file,
                    used.line,
                    used.column,
                    len(action),
                    f"A green pull request says nothing about it. Put `{name}` in a group of {FILE} whose name fits "
                    f"`{manual}`, one for each kind (`applies-to: {SECURITY}`).",
                )


@optional_rule
def automerged_security_update(repo: Repository, workflow: str, manual: str) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that what a group holds back for someone to merge is held back for security updates too.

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

    ## Options
    - `workflow`: what merges the updates, as a pattern for what a workflow here `uses`: `*/dependabot-automerge.yml`.
      A repository without it is left alone.
    - `manual`: a pattern for the names of the groups that it leaves to someone: `*-manual`.
    """
    for update in updates(repo, workflow):
        # Dependabot has no security updates for images.
        if str(update.get("package-ecosystem", "")).startswith("docker"):
            continue
        for title, said in mapping(update.get("groups")).items():
            group = mapping(said)
            if not fnmatchcase(title, manual) or group.get("applies-to", VERSION) != VERSION:
                continue
            for pattern in map(text_of, sequence(group.get("patterns")) or [title]):
                if not fnmatchcase(group_of(update, pattern, SECURITY), manual):
                    what = f" of `{pattern}`" if "patterns" in group else ""
                    yield Diagnostic(
                        f"`{title}` holds back version updates{what}, but not security updates",
                        FILE,
                        pattern.line,
                        pattern.column,
                        len(pattern),
                        "A group is about version updates unless it says otherwise, so these are merged unseen. Add "
                        f"one with `applies-to: {SECURITY}` and the same patterns, whose name fits `{manual}` too.",
                    )
