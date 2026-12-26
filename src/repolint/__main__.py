"""Lints the repository you are in: its scripts, workflows and documents, and whether they agree."""

import argparse
import os
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import groupby
from pathlib import Path

from repolint import rules as rules  # Brings the rules in.
from repolint.diagnostic import FORMATS, Diagnostic
from repolint.repository import Repository, Stop, run
from repolint.rule import RULES
from repolint.run import LIMIT, run_checks
from repolint.settings import Settings, read_settings
from repolint.suppression import suppress

# Mostly it takes one round of repairs, sometimes two.
ROUNDS = 10
# A file with something to repair: its name, what is in it, and the rule that found it.
type State = tuple[str, bytes, str]


def names(text: str) -> list[str]:
    return [name for name in text.split(",") if name]


def lint(select: list[str], ignore: list[str]) -> tuple[Settings, list[Diagnostic]]:
    repo = Repository()
    settings = read_settings(repo, select, ignore)
    # Most of the time goes into other programs, which run at the same time.
    with ThreadPoolExecutor(max(1, len(settings.rules))) as pool:
        batches = pool.map(
            lambda name: [
                replace(each, rule=name) for each in RULES[name].check(repo, **settings.options.get(name, {}))
            ],
            settings.rules,
        )
        found = [each for batch in batches for each in batch]
    left = suppress(repo, settings.rules, settings.suppressions, found)
    return settings, sorted(left, key=lambda each: each.order)


def repair(settings: Settings, found: list[Diagnostic]) -> None:
    repo = Repository()
    for name, each in RULES.items():
        if each.fix and (its := [one for one in found if one.rule == name and one.fixable]):
            each.fix(repo, its, **settings.options.get(name, {}))


def repair_all(settings: Settings, found: list[Diagnostic], select: list[str], ignore: list[str]) -> list[Diagnostic]:
    """Repairs until nothing is left to repair, because what one fix writes can still be wrong for another rule.

    Two rules can also undo each other. Then it ends when everything is as it was before.
    """
    rounds: list[set[State]] = []
    while now := {(each.file, Path(each.file).read_bytes(), each.rule) for each in found if each.fixable}:
        if now in rounds or len(rounds) == ROUNDS:
            report_endless(rounds[rounds.index(now) if now in rounds else -2 :])
            break
        rounds.append(now)
        repair(settings, found)
        settings, found = lint(select, ignore)
    return found


def report_endless(rounds: list[set[State]]) -> None:
    for file, states in groupby(sorted(set().union(*rounds)), key=lambda state: state[0]):
        _, contents, rules = zip(*states, strict=True)
        # A fix that changed nothing is no part of it. What it is for is still reported.
        if len(set(contents)) > 1:
            names = " or ".join(f"`{rule}`" for rule in sorted(set(rules)))
            print(
                f"repolint: stopped fixing {file}, where each fix makes another one necessary; "
                f"leave out {names} there, with `per-file-ignores` in `repolint.toml`",
                file=sys.stderr,
            )


def check(fix: bool, select: list[str], ignore: list[str], output: str) -> int:
    if output not in FORMATS:
        raise Stop(f"there is no output format `{output}`, only {', '.join(FORMATS)}")
    top = run("git", "rev-parse", "--show-toplevel", expect=(0, 128)).stdout.strip()
    if not top:
        raise Stop("this is not a git repository")
    os.chdir(top)

    settings, found = lint(select, ignore)
    total = len(found)
    if fix:
        found = repair_all(settings, found, select, ignore)
        total = max(total, len(found))

    text = Repository().text
    for each in found:
        lines = text(each.file).split("\n") if each.line else []
        shown = replace(each, fixable=each.fixable and not fix)
        print(FORMATS[output](shown, lines[each.line - 1] if each.line <= len(lines) and lines else ""))
    if not total:
        print("All checks passed!")
        return 0
    outcome = f" ({total - len(found)} fixed, {len(found)} remaining)" if fix else ""
    print(f"Found {total} error{'s' * (total != 1)}{outcome}.")
    if fixable := sum(each.fixable for each in found) * (not fix):
        print(f"[*] {fixable} fixable with `--fix`.")
    return 1 if found else 0


def explain(name: str) -> int:
    if not name:
        width = max(map(len, RULES))
        for each in sorted(RULES):
            print(f"{each:{width}}  {RULES[each].summary}{'' if RULES[each].default else ' (off by default)'}")
        return 0
    if name not in RULES:
        raise Stop(f"there is no rule `{name}`; `repolint rule` lists them all")
    fixable = "Fix is available.\n\n" if RULES[name].fix else ""
    off = "" if RULES[name].default else "Off by default: `extend-select` in `repolint.toml` turns it on.\n\n"
    print(f"# {name}\n\n{fixable}{off}{RULES[name].explanation}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(prog="repolint", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    checking = commands.add_parser("check", help="lint the repository")
    checking.add_argument("--fix", action="store_true", help="repair what can be repaired, then report the rest")
    checking.add_argument("--select", type=names, default=[], metavar="RULES", help="only these, separated by commas")
    checking.add_argument("--ignore", type=names, default=[], metavar="RULES", help="all but these")
    checking.add_argument(
        "--output-format",
        default=os.environ.get("REPOLINT_OUTPUT_FORMAT", "full"),
        metavar="FORMAT",
        help=f"{', '.join(FORMATS)} [REPOLINT_OUTPUT_FORMAT]",
    )

    explaining = commands.add_parser("rule", help="explain a rule, or list them all")
    explaining.add_argument("name", nargs="?", default="")

    running = commands.add_parser("run", help="run a repository's checks at the same time")
    running.add_argument("--warn-after", type=int, default=LIMIT, metavar="SECONDS", help=f"{LIMIT} by default")
    running.add_argument("runner", help='what runs a check: task, "pnpm run"')
    running.add_argument("checks", nargs="+", help="those after a `then` wait for those before it")

    given = parser.parse_args()
    try:
        match given.command:
            case "check":
                status = check(given.fix, given.select, given.ignore, given.output_format)
            case "rule":
                status = explain(given.name)
            case _:
                status = run_checks(given.runner, given.checks, given.warn_after)
    except Stop as stopped:
        print(f"repolint: {stopped}", file=sys.stderr)
        status = 2
    except Exception:
        # Python would end with 1, which here says that a rule found something.
        traceback.print_exc()
        print("repolint: this is a bug, report it at https://github.com/hsin19/repolint/issues", file=sys.stderr)
        status = 2
    sys.exit(status)


if __name__ == "__main__":
    main()
