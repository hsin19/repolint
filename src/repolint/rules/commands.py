"""The commands every repository has, `check:slim`, `check` and `fix`, and whether CI runs the same checks.

Only for a repository that runs its checks with `repolint run`. Others do as they like.
"""

import re
import shlex
from collections.abc import Iterator
from itertools import takewhile
from typing import Any

from repolint.diagnostic import Diagnostic
from repolint.parse import Text, mapping, sequence, text_of
from repolint.repository import Repository
from repolint.rule import rule
from repolint.rules.workflows import on_pull_request, steps

COMMANDS = {
    "check:slim": "It is for after every change: all of `check` but the end-to-end tests.",
    "check": "It is for before a pull request: all that CI runs.",
    "fix": "It repairs what can be repaired.",
}
# What a workflow does before it can check anything.
SETUP = re.compile(r"(^|:)(install|setup)$")
RUN = "repolint run "


def command_file(repo: Repository) -> str:
    return next((file for file in ("Taskfile.yml", "package.json") if RUN in repo.text(file)), "")


def commands(repo: Repository, file: str) -> dict[Any, list[str]]:
    """Every command and the lines it runs. Calling another one is a line too."""

    def lines(value: Any) -> Iterator[str]:
        for each in value if isinstance(value, list) else [value]:
            if isinstance(each, str):
                yield each
            elif "task" in mapping(each):
                yield f"task {each['task']}"
            else:
                yield str(mapping(each).get("cmd", ""))

    said = mapping(repo.yaml(file))
    if file == "package.json":
        return {name: [text_of(script)] for name, script in mapping(said.get("scripts")).items()}
    found = {}
    for name, task in mapping(said.get("tasks")).items():
        body = mapping(task) or {"cmds": task}
        found[name] = [f"task {each}" for each in sequence(body.get("deps"))]
        found[name] += lines(body.get("cmds", body.get("cmd", [])))
    return found


def words(line: str) -> list[str]:
    """The words of the first command in a line of shell."""
    lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        return list(takewhile(lambda word: not re.fullmatch(r"[&|;<>()]+", word), lexer))
    except ValueError:  # A quote without its other half.
        return []


class Checks:
    """What `check` runs here, and what a pull request runs of it."""

    def __init__(self, repo: Repository) -> None:
        self.file = command_file(repo)
        self.commands = commands(repo, self.file)
        self.runner = ""
        self.slim: set[str] = set()
        lines = [line.partition(RUN) for name in ("check:slim", "check") for line in self.commands.get(name, [])]
        for _, called, listed in lines:
            if called:
                self.slim |= self.listed(listed)
        # `check` calls the others by the same runner.
        calls = re.compile(rf"(?:^|\s){re.escape(self.runner)} ([\w:.-]+)")
        self.local = self.slim.union(*(calls.findall(before) for before, _, _ in lines)) - {"check:slim"}
        # What only CI runs, and where.
        self.extra: dict[str, tuple[str, int, int]] = {}
        self.ran: set[str] = set()
        for file in sorted(on_pull_request(repo)):
            text = repo.text(file).split("\n")
            for step in steps(repo, file):
                for name in self.look(step):
                    command, first = f"{self.runner} {name}", step["run"].line
                    number = next(each for each in range(first, len(text) + 1) if command in text[each - 1])
                    self.extra.setdefault(name, (file, number, text[number - 1].index(command) + 1))

    def listed(self, text: str) -> set[str]:
        said = words(text)
        if said[:1] == ["--warn-after"]:
            said = said[2:]
        self.runner = said[0] if said else ""
        return {check.split(" ")[0] for check in said[1:] if check != "then"}

    def look(self, step: dict[Any, Any]) -> Iterator[str]:
        """Notes what a step of CI runs, and gives back what `check` does not have."""
        # With `args: ''` the action only sets repolint up.
        if "/repolint@" in text_of(step.get("uses")) and mapping(step.get("with")).get("args") != "":
            self.ran |= {name for name, lines in self.commands.items() if "repolint check" in " ".join(lines)}
        runner = re.escape(self.runner)
        for name in re.findall(rf"^\s*{runner} ([\w:.-]+)", text_of(step.get("run")), re.MULTILINE):
            # `test:ci` counts as `test` while that is what it calls, with more flags.
            called = re.fullmatch(rf"{runner} (\S+)[^&|;]*", " && ".join(self.commands.get(name, [])))
            check = called[1] if called and name not in self.local else name
            self.ran |= {"check": self.local, "check:slim": self.slim}.get(check, {check})
            if check not in {*self.local, "check", "check:slim"} and not SETUP.search(check):
                yield name


@rule
def missing_command(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that the repository has the commands `check:slim`, `check` and `fix`, in `Taskfile.yml` or
    `package.json`. Only for one that runs its checks with `repolint run`.

    ## Why is this bad?
    People and agents run what they know from the last repository, and here it is not there or does something else.
    """
    if file := command_file(repo):
        there = commands(repo, file)
        for name, purpose in COMMANDS.items():
            if name not in there:
                yield Diagnostic(f"There is no `{name}`", file, help=purpose)


@rule
def ci_only_check(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that a pull request runs no check that `check` leaves out. Only for a repository that runs its checks
    with `repolint run`.

    ## Why is this bad?
    What passed on a laptop then fails in CI, minutes later.
    """
    if not command_file(repo):
        return
    checks = Checks(repo)
    for name, (file, line, column) in checks.extra.items():
        yield Diagnostic(
            f"`check` does not run `{name}`, and CI does",
            file,
            line,
            column,
            len(f"{checks.runner} {name}"),
            f"What passed on a laptop fails here. Add it to `check:slim` in {checks.file}, or to `check` when it is an "
            "end-to-end test.",
        )


@rule
def local_only_check(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that a pull request runs every check that `check` does. Only for a repository that runs its checks with
    `repolint run`.

    ## Why is this bad?
    A change gets in with a check that fails, which nobody ran.
    """
    if not command_file(repo):
        return
    checks = Checks(repo)
    places = {str(name): name for name in checks.commands}
    for name in sorted(checks.local - checks.ran):
        where = places.get(name, Text())
        yield Diagnostic(
            f"No pull request runs `{name}`",
            checks.file,
            where.line,
            where.column or 1,
            len(name),
            "A change can break it and nobody notices. Add it as a step to the workflow that checks pull requests.",
        )


@rule
def misplaced_test(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that every test is where something runs it. Playwright runs `*.spec.ts` in `e2e/`, and Vitest `*.test.ts`
    anywhere else. Only for a repository that runs its checks with `repolint run`.

    ## Why is this bad?
    A test that nothing runs looks just like one that passes.
    """
    if not command_file(repo):
        return
    for file in repo.matching(r"\.(test|spec)\.[cm]?[jt]sx?$"):
        in_browser = "e2e" in file.split("/")[:-1]
        if (".spec." in file.rpartition("/")[2]) != in_browser:
            help = "Vitest runs `*.test.ts` outside of `e2e/`, and Playwright `*.spec.ts` in it. Rename it or move it."
            yield Diagnostic("Nothing runs this test", file, help=help)
