"""GitHub workflows and actions."""

import json
import os
import re
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from repolint.diagnostic import Diagnostic
from repolint.parse import Text, mapping, sequence, text_of
from repolint.repository import Repository, run
from repolint.rule import rule

WORKFLOW = r"^\.github/workflows/[^/]+\.ya?ml$"
ACTION = r"^\.github/.+\.ya?ml$|(^|/)action\.ya?ml$"
# How an action of the same repository begins.
LOCAL = ("./", "$/")
# An action as a line of YAML has it, up to the end of the line.
USED = re.compile(r"""(["']?)([^\s"',}]+)\1\s*(?:#.*)?""")
COMMIT = re.compile(r"@[0-9a-f]{40}$")
PINNED = re.compile(r"""["']?\S+@[0-9a-f]{40}["']? # v?\d""")
RELEASE = re.compile(r"refs/tags/(v?\d+(?:\.\d+)*)(?:\^\{\})?")


def steps(repo: Repository, file: str) -> Iterator[dict[Any, Any]]:
    """The steps of a workflow or an action, and the jobs that call another workflow."""
    said = mapping(repo.yaml(file))
    for job in mapping(said.get("jobs")).values():
        yield mapping(job)
        yield from map(mapping, sequence(mapping(job).get("steps")))
    yield from map(mapping, sequence(mapping(said.get("runs")).get("steps")))


def uses(repo: Repository, file: str) -> list[Text]:
    return [step["uses"] for step in steps(repo, file) if isinstance(step.get("uses"), Text)]


def on_pull_request(repo: Repository) -> set[str]:
    """The workflows that a pull request runs, and what those call in turn."""
    todo = []
    for file in repo.matching(WORKFLOW):
        triggers = mapping(repo.yaml(file)).get("on")
        names = map(text_of, triggers if isinstance(triggers, (dict, list)) else [triggers])
        if {"pull_request", "pull_request_target"}.intersection(names):
            todo.append(file)
    reached: set[str] = set()
    while todo:
        if (file := todo.pop()) in reached:
            continue
        reached.add(file)
        for used in uses(repo, file):
            if used.startswith(LOCAL):
                called = [os.path.normpath(os.path.join(used[2:], name)) for name in ("", "action.yml", "action.yaml")]
                todo += [path for path in called if path in repo.files]
    return reached


def owner(repo: Repository) -> str:
    """Whose repository this is on GitHub."""
    remote = run("git", "config", "--get", "remote.origin.url").stdout
    found = re.search(r"github\.com[:/]([^/]+)/", remote)
    return found[1] if found else os.environ.get("GITHUB_REPOSITORY_OWNER", "")


@rule
def actionlint(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Runs [actionlint](https://github.com/rhysd/actionlint) on the workflows, and ShellCheck on the scripts in them.

    ## Why is this bad?
    A mistake in a workflow shows once it runs, and in one that deploys, that is after the merge.

    What actionlint gets wrong is left out where it looks for that, in `.github/actionlint.yaml`.
    """
    if not repo.matching(WORKFLOW):
        return
    # Not pyflakes: whether it runs would depend on the computer.
    for each in json.loads(run("actionlint", "-no-color", "-pyflakes=", "-format", "{{json .}}").stdout):
        width = each["end_column"] - each["column"] + 1
        message = f"{each['message']} [{each['kind']}]"
        # A file that is no YAML has its mistake in column 0.
        yield Diagnostic(message, each["filepath"], each["line"], max(1, each["column"]), width)


@rule
def unpinned_action(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that a workflow names an action by a commit, with its version in a comment. One of the repository's own
    owner may go by a tag.

    ## Why is this bad?
    Who gets into the action's repository can move its tags to other code, which then runs with the secrets of every
    repository that uses it. A commit stays what it is, and Dependabot updates it together with the comment.

    ## Example
    ```yaml
    - uses: someone/tool@v2
    ```

    Use instead:
    ```yaml
    - uses: someone/tool@3d3c42e5aac5ba805825da76410c181273ba90b1 # v2.10.0
    ```
    """
    own = (*LOCAL, "docker://", f"{owner(repo)}/")
    for file in repo.matching(ACTION):
        lines = repo.text(file).split("\n")
        for used in uses(repo, file):
            if used.startswith(own) or PINNED.match(lines[used.line - 1], used.column - 1):
                continue
            message = f"`{used}` is not pinned to a commit"
            help = (
                "A tag can be moved to other code, which then runs with this repository's secrets. Write "
                "`<action>@<commit> # v<version>`; Dependabot updates both."
            )
            if COMMIT.search(used):
                message = "This commit does not say which version it is"
                help = "Add `# v<version>`, which is what people read. Dependabot updates it with the commit."
            yield Diagnostic(message, file, used.line, used.column, len(used), help, fixable=True)


def newest(used: str) -> str | None:
    """The newest release that `used` allows, as <action>@<commit> # <version>."""
    action, _, ref = used.partition("@")
    repository = "/".join(action.split("/")[:2])
    releases = {}
    for row in run(
        "git", "ls-remote", "--tags", f"https://github.com/{repository}", expect=(0, 128)
    ).stdout.splitlines():
        commit, name = row.split("\t")
        # An annotated tag is listed twice; the second row, with ^{}, has the commit.
        if version := RELEASE.fullmatch(name):
            releases[version[1]] = commit
    allowed = [version for version, commit in releases.items() if commit == ref or f"{version}.".startswith(f"{ref}.")]
    if not allowed:
        return None
    best = max(allowed, key=lambda version: [int(number) for number in version.lstrip("v").split(".")])
    return f"{action}@{releases[best]} # {best}"


@unpinned_action.fixed_by
def pin(repo: Repository, found: list[Diagnostic]) -> None:
    lines = {each.file: repo.text(each.file).split("\n") for each in found}
    places = {}
    for each in found:
        if used := USED.fullmatch(lines[each.file][each.line - 1], each.column - 1):
            places[each.file, each.line - 1, each.column - 1] = used[2]
    with ThreadPoolExecutor() as pool:
        for (file, line, column), pinned in zip(places, pool.map(newest, places.values()), strict=True):
            if pinned:
                lines[file][line] = lines[file][line][:column] + pinned
                Path(file).write_text("\n".join(lines[file]), encoding="utf-8")


@rule
def missing_timeout(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that every job of a workflow says how long it may take.

    ## Why is this bad?
    Without `timeout-minutes` a job that hangs is stopped after six hours. Until then it uses up minutes, and holds
    up what waits for it.

    ## Example
    ```yaml
    jobs:
      test:
        runs-on: ubuntu-latest
        timeout-minutes: 10
    ```
    """
    for file in repo.matching(WORKFLOW):
        for name, job in mapping(mapping(repo.yaml(file)).get("jobs")).items():
            if "runs-on" in mapping(job) and "timeout-minutes" not in job:
                yield Diagnostic(
                    f"Job `{name}` has no `timeout-minutes`",
                    file,
                    name.line,
                    name.column,
                    len(name),
                    "One that hangs is only stopped after six hours. Give it a few times what it takes now.",
                )
