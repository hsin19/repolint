"""What README.md says about the program has to be what the program says."""

import re
import subprocess
from pathlib import Path

from test_mdtest import FOLDER, REPOLINT

README = Path(__file__).parent.parent.joinpath("README.md").read_text(encoding="utf-8")


def test_lists_every_rule() -> None:
    rules = subprocess.run([REPOLINT, "rule"], capture_output=True, text=True, check=True).stdout.splitlines()
    row = re.compile(r"^\| `([a-z-]+)` +\| (.+?) +\| .* \|$", re.MULTILINE)
    on, _, off = README.partition("These are off by default.")
    listed = row.findall(on) + [(name, f"{what} (off by default)") for name, what in row.findall(off)]
    assert sorted(listed) == [tuple(re.split(r"  +", rule, maxsplit=1)) for rule in rules]


def test_shows_what_the_commands_print() -> None:
    cases = (FOLDER / "readme.md").read_text(encoding="utf-8")
    shown = re.findall(r"^```console\n(.+?)^```$", README, re.MULTILINE | re.DOTALL)
    assert shown
    assert [example for example in shown if example not in cases] == []
