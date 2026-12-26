"""README.md has to list every rule with what `repolint rule` says about it."""

import re
import subprocess
from pathlib import Path

from test_mdtest import REPOLINT


def test_readme_lists_every_rule() -> None:
    rules = subprocess.run([REPOLINT, "rule"], capture_output=True, text=True, check=True).stdout.splitlines()
    readme = Path(__file__).parent.parent.joinpath("README.md").read_text(encoding="utf-8")
    listed = re.findall(r"^\| `([a-z-]+)` +\| (.+?) +\| .* \|$", readme, re.MULTILINE)
    assert sorted(listed) == [tuple(re.split(r"  +", rule, maxsplit=1)) for rule in rules]
