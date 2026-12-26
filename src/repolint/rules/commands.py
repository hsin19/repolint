"""The commands of a repository, in `Taskfile.yml` or `package.json`, and whether CI runs the same checks."""

import re
import shlex
from collections.abc import Iterable, Iterator
from contextlib import suppress
from dataclasses import dataclass
from itertools import chain, groupby, pairwise, takewhile
from pathlib import PurePosixPath
from typing import Any

from repolint.diagnostic import Diagnostic
from repolint.parse import Text, mapping, sequence, text_of
from repolint.repository import Repository
from repolint.rule import optional_rule
from repolint.rules.workflows import on_pull_request, steps

FILES = ("Taskfile.yml", "package.json")
NAME = re.compile(r"\w[\w:.-]*")
# What ends a command in a line of shell.
END = re.compile(r"[&|;<>()]+")
# What a workflow does before it can check anything.
SETUP = re.compile(r"(^|:)(install|setup)$")
# The options of `repolint run` and of `task` that have a value.
VALUED = re.compile(
    r"--warn-after|-[CIdot]|--(concurrency|interval|dir|output(-group-(begin|end))?|taskfile|sort|temp-dir|timeout|"
    r"expiry|trusted-hosts|remote-cache-dir|cacert|cert(-key)?)"
)
# With one of these, `task` reads another Taskfile.
ELSEWHERE = re.compile(r"(-d|--dir|-g|--global|-t|--taskfile)(=|$)")


def read_commands(repo: Repository, file: str) -> dict[Any, list[str]]:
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


def command_file(repo: Repository, wanted: Iterable[str]) -> str:
    """The file that has the commands. Of two, the one with more of those that are wanted."""
    there = [file for file in FILES if isinstance(repo.yaml(file), dict)]
    return max(there, key=lambda file: len(read_commands(repo, file).keys() & set(wanted)), default="")


def split(shell: str) -> Iterator[list[str]]:
    """The commands in a piece of shell, each as its words."""
    for line in shell.replace("\\\n", " ").split("\n"):
        lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        # Where a quote lacks its other half.
        with suppress(ValueError):
            yield from [list(words) for end, words in groupby(lexer, lambda word: bool(END.fullmatch(word))) if not end]


def arguments(words: Iterable[str]) -> list[str]:
    """The words after a command that are neither an option nor the value of one."""
    return [
        word for before, word in pairwise(["", *words]) if not VALUED.fullmatch(before) and not word.startswith("-")
    ]


@dataclass(frozen=True)
class Call:
    """Where a workflow calls a command."""

    name: str
    file: str
    line: int
    column: int
    width: int


class Checks:
    """What the command for all checks runs, with all that it calls in turn, and what a pull request runs."""

    def __init__(self, repo: Repository, file: str, command: str) -> None:
        self.file = file
        self.commands = read_commands(repo, file)
        self.local = self.work([command]) if command in self.commands else set()
        self.in_ci: list[Call] = []
        self.ran: set[str] = set()
        for workflow in sorted(on_pull_request(repo)):
            for step in steps(repo, workflow):
                # With `args: ''` the action only sets repolint up.
                if "/repolint@" in text_of(step.get("uses")) and mapping(step.get("with")).get("args") != "":
                    self.ran |= {name for name, lines in self.commands.items() if "repolint check" in " ".join(lines)}
                run = text_of(step.get("run"))
                self.in_ci += [
                    self.place(repo, workflow, run, name) for words in split(run) for name in self.calls(words)
                ]
        self.ran |= self.work(call.name for call in self.in_ci)

    def calls(self, words: list[str]) -> list[str]:
        """Which of the commands a line calls, given as its words."""
        words = [word for word in words if word not in ("-s", "--silent")]
        for number, word in enumerate(words, 1):
            match PurePosixPath(word).name, words[number:]:
                case "echo", _:
                    return []
                case "repolint", ["run", *told]:
                    runner, *checks = arguments(told) or [""]
                    called = [self.calls([*runner.split(), *each.split()]) for each in checks if each != "then"]
                    return list(chain.from_iterable(called))
                # One call can be for several, and after `--` comes what is for them.
                case "task", told if self.file == "Taskfile.yml":
                    told = list(takewhile(lambda each: each != "--", told))
                    if any(map(ELSEWHERE.match, told)) and self.file not in told:
                        return []
                    return list(filter(NAME.fullmatch, arguments(told)))
                case "npm" | "pnpm" | "yarn" | "bun", ["run", name, *_] if self.file == "package.json":
                    return list(filter(NAME.fullmatch, [name]))
                case "npm" | "pnpm" | "yarn" | "bun", [name, *_] if (
                    name in self.commands and self.file == "package.json"
                ):
                    return [name]
        return []

    def work(self, names: Iterable[str]) -> set[str]:
        """Of these commands and all that they call in turn, those that do more than call others."""
        todo, seen, found = list(names), set[str](), set[str]()
        while todo:
            if (name := todo.pop()) in seen:
                continue
            seen.add(name)
            called = [
                self.calls(words) for line in self.commands.get(name, []) for words in split(line) if words[0] != "echo"
            ]
            if not called or not all(called):
                found.add(name)
            todo += chain.from_iterable(called)
        return found

    def place(self, repo: Repository, file: str, run: Text, name: str) -> Call:
        lines = list(enumerate(repo.text(file).split("\n")[run.line - 1 : run.end], run.line))
        called = rf"(?<![\w:.-]){re.escape(name)}(?![\w:.-])"
        # The second for a call over two lines.
        for wanted in (rf"\b(?:repolint|task|npm|pnpm|yarn|bun)\b[^&|;]*?{called}", called):
            for number, line in lines:
                if found := re.search(wanted, line):
                    return Call(name, file, number, found.start() + 1, len(found[0]))
        return Call(name, file, run.line, run.column, 1)


@optional_rule
def missing_command(repo: Repository, commands: dict[str, str]) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that the repository has certain commands, in `Taskfile.yml` or `package.json`.

    ## Why is this bad?
    People and agents run what they know from the last repository, and here it is not there or does something else.

    ## Options
    - `commands`: a table of the commands, each with what it is for. A message about one says that.
    """
    if file := command_file(repo, commands):
        there = read_commands(repo, file)
        for name, purpose in commands.items():
            if name not in there:
                yield Diagnostic(f"There is no `{name}`", file, help=purpose)


@optional_rule
def ci_only_check(repo: Repository, command: str = "check") -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that a pull request runs no command that `check` leaves out. `check` is the one in `Taskfile.yml` or
    `package.json` that runs all checks. What is named `install` or `setup` is no check.

    ## Why is this bad?
    What passed on a laptop then fails in CI, minutes later.

    ## Options
    - `command`: the name of that command, when it is not `check`.
    """
    if not (file := command_file(repo, [command])):
        return
    checks = Checks(repo, file, command)
    said = set()
    for call in checks.in_ci:
        if call.name in said or SETUP.search(call.name) or checks.work([call.name]) <= checks.local:
            continue
        said.add(call.name)
        yield Diagnostic(
            f"`{command}` does not run `{call.name}`, and CI does",
            call.file,
            call.line,
            call.column,
            call.width,
            f"What passed on a laptop fails here. Add it to `{command}` in {file}, or to a command that it calls.",
        )


@optional_rule
def local_only_check(repo: Repository, command: str = "check") -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that a pull request runs every command that `check` does. `check` is the one in `Taskfile.yml` or
    `package.json` that runs all checks.

    ## Why is this bad?
    A change gets in with a check that fails, which nobody ran.

    ## Options
    - `command`: the name of that command, when it is not `check`.
    """
    if not (file := command_file(repo, [command])):
        return
    checks = Checks(repo, file, command)
    places = {str(name): name for name in checks.commands}
    for name in checks.local - checks.ran:
        where = places.get(name, Text())
        yield Diagnostic(
            f"No pull request runs `{name}`",
            file,
            where.line,
            where.column,
            len(name),
            "A change can break it and nobody notices. Add it as a step to the workflow that checks pull requests.",
        )


# Which configs say where a tool looks for tests, and what they say it with.
TESTS = {
    "Vitest": (r"(^|/)vite(st)?\.config\.[cm]?[jt]s$", r"\btest:\s*\{", r"\binclude:\s*\[([^\]]*)\]"),
    "Playwright": (r"(^|/)playwright\.config\.[cm]?[jt]s$", r"\btestDir:", r"\btestDir:(.*)"),
}


def looked_for(repo: Repository, test: str, tool: str) -> tuple[str, list[str]]:
    """The nearest config that says where the tool looks for this test, and the globs in it."""
    configs, about, where = TESTS[tool]
    near = [
        config
        for config in repo.matching(configs)
        if PurePosixPath(config).parent in PurePosixPath(test).parents and re.search(about, repo.text(config))
    ]
    # Vitest takes vitest.config before vite.config, as the alphabet has it.
    config = max(near, key=lambda each: (each.count("/"), each), default="")
    said = re.findall(r"[\"'`]([^\"'`]+)[\"'`]", " ".join(re.findall(where, repo.text(config))))
    return config, [f"{each}/**" for each in said] if tool == "Playwright" else [
        each for each in said if "test" in each
    ]


def takes(glob: str, file: str) -> bool:
    """Whether a glob takes a file. One with more to it than `**`, `*` and `{a,b}` is said to."""
    if not re.fullmatch(r"([\w./* @-]|\{[\w./* @,-]+\})+", glob):
        return True
    regex = {"**/": "(.*/)?", "**": ".*", "*": "[^/]*", "{": "(", ",": "|", "}": ")"}
    parts = re.findall(r"\*\*/|\*\*|[*{,}]|[^*{,}]+", glob.removeprefix("./"))
    return re.fullmatch("".join(regex.get(part) or re.escape(part) for part in parts), file) is not None


@optional_rule
def misplaced_test(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that every test is where something runs it. In `e2e/` that is Playwright, for `*.spec.ts`, and anywhere
    else Vitest, for `*.test.ts`, each as far as `testDir` or `include` in its config reaches.

    ## Why is this bad?
    A test that nothing runs looks just like one that passes.
    """
    for file in repo.matching(r"\.(test|spec)\.[cm]?[jt]sx?$"):
        tool, name = ("Playwright", "*.spec.ts") if "e2e" in file.split("/")[:-1] else ("Vitest", "*.test.ts")
        config, globs = looked_for(repo, file, tool)
        inside = file.removeprefix(config.rpartition("/")[0] + "/")
        if not file.endswith(name[1:]):
            help = "In `e2e/` a test is for Playwright, anywhere else for Vitest. Rename it or move it."
            yield Diagnostic(f"A test for {tool} should be named `{name}`", file, help=help)
        elif globs and not any(takes(glob, inside) for glob in globs):
            only = ", ".join(f"`{glob}`" for glob in globs)
            help = f"By {config}, {tool} only takes {only}. Move the test, or add its folder there."
            yield Diagnostic("Nothing runs this test", file, help=help)
