"""Shell scripts."""

import json
import os
import re
from collections.abc import Iterator, Sequence
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from repolint.diagnostic import Diagnostic
from repolint.parse import place
from repolint.repository import Repository, Stop, run
from repolint.rule import rule

SHELLCHECK = ("shellcheck", "--format=json1", "--external-sources", "--source-path=SCRIPTDIR")
SHEBANG = re.compile(r"#!.*(?:/|env )(?:ba)?sh\s")
UNBRACED = re.compile(r"(?<!\\)\$[A-Za-z_][A-Za-z0-9_]*(?=[^\x00-\x7f])")


def scripts(repo: Repository) -> list[str]:
    return [file for file in repo.files if file.endswith((".sh", ".bash")) or SHEBANG.match(repo.text(file))]


@rule
def shellcheck(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Runs [ShellCheck](https://www.shellcheck.net) on every shell script. One without an extension is known by its
    first line.

    ## Why is this bad?
    The shell runs what a typo or a missing quote makes of a line, and says nothing about it.

    ## Example
    ```bash
    rm -r $folder/build
    ```

    Use instead:
    ```bash
    rm -r "${folder:?}/build"
    ```

    What ShellCheck gets wrong is left out where it looks for that, with a `# shellcheck disable=` comment.
    """
    files = scripts(repo)

    def look(batch: list[str]) -> list[dict[str, Any]]:
        comments: list[dict[str, Any]] = json.loads(run(*SHELLCHECK, *batch).stdout)["comments"]
        return comments

    # One shellcheck uses one core.
    cores = min(os.cpu_count() or 1, len(files))
    with ThreadPoolExecutor(max(1, cores)) as pool:
        for comments in pool.map(look, [files[start::cores] for start in range(cores)]):
            for each in comments:
                code = f"SC{each['code']}"
                width = each["endColumn"] - each["column"] if each["endLine"] == each["line"] else 1
                yield Diagnostic(
                    f"{code} {each['message']}",
                    each["file"],
                    each["line"],
                    each["column"],
                    width,
                    f"https://www.shellcheck.net/wiki/{code}",
                )


@rule
def shfmt(repo: Repository, args: Sequence[str] = ()) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks the layout of shell scripts with [shfmt](https://github.com/mvdan/sh).

    ## Why is this bad?
    When layout is not decided once, every change can carry a few lines of it, which hide what changed.

    ## Options
    - `args`: the flags for the layout, such as `["--indent=4"]`. Without them shfmt goes by an `.editorconfig`, or
      indents with tabs.
    """
    if not (files := scripts(repo)):
        return
    done = run("shfmt", *args, "--list", *files)
    broken = re.findall(r"^(.+?):(\d+):(\d+): (.+)$", done.stderr, re.MULTILINE)
    if done.returncode and not done.stdout and not broken:
        raise Stop(f"shfmt failed: {done.stderr.strip()}")
    for file in done.stdout.splitlines():
        yield Diagnostic("Not formatted", file, fixable=True)
    for file, line, column, message in broken:
        yield Diagnostic(message, file, int(line), int(column))


@shfmt.fixed_by
def format_scripts(repo: Repository, found: list[Diagnostic], args: Sequence[str] = ()) -> None:
    run("shfmt", *args, "--write", *(each.file for each in found))


@rule
def unbraced_variable(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks for a variable directly before a character that is not ASCII, such as Chinese.

    ## Why is this bad?
    The bash that macOS brings, 3.2, takes that character for a part of the name. It stops with "unbound variable",
    or prints nothing, and only when it gets to that line.

    ## Example
    ```bash
    echo "$name，完成"
    ```

    Use instead:
    ```bash
    echo "${name}，完成"
    ```
    """
    for file in scripts(repo):
        text = repo.text(file)
        lines = text.split("\n")
        for found in UNBRACED.finditer(text):
            line, column = place(text, found.start())
            if not lines[line - 1].lstrip().startswith("#"):
                name = found[0]
                yield Diagnostic(
                    f"`{name}` is followed by a character that is not ASCII",
                    file,
                    line,
                    column,
                    len(name),
                    f"macOS's bash 3.2 takes it for a part of the name. Write `${{{name[1:]}}}`.",
                )
