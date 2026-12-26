"""Runs the cases in tests/mdtest: each builds the repository it shows, and compares all that its commands print.

They are text, so that they stay as they are when the tool is rewritten: REPOLINT names the program to test.
To write what the commands print into the cases, and then see in the diff what changed:

    uv run python tests/test_mdtest.py [file...]
"""

import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import pytest

FOLDER = Path(__file__).parent / "mdtest"
REPOLINT = os.environ.get("REPOLINT") or str(Path(sys.executable).with_name("repolint"))
FENCE = re.compile(r"(`{3,})(\w*)$")
NAME = re.compile(r"`([^`]+)`:$")


@dataclass
class Case:
    """A section with commands. The files of the sections around it are there too."""

    title: str
    files: dict[str, str]
    # Where each block of commands starts and ends in the document, and what it says.
    blocks: list[tuple[int, int, str]] = field(default_factory=list)

    def run(self) -> list[str]:
        """What the blocks have to say, going by what the commands print now."""
        with tempfile.TemporaryDirectory() as folder:
            root, tools = Path(folder, "repo"), Path(folder, "tools")
            tools.mkdir()
            (tools / "repolint").symlink_to(REPOLINT)
            # Nothing of this computer's: not its git settings, and not that it is CI.
            env = {
                "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}",
                "HOME": os.environ["HOME"],
                "LC_ALL": "en_US.UTF-8" if sys.platform == "darwin" else "C.UTF-8",
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_CONFIG_SYSTEM": os.devnull,
                **{f"GIT_{who}_NAME": "Someone" for who in ("AUTHOR", "COMMITTER")},
                **{f"GIT_{who}_EMAIL": "someone@example.com" for who in ("AUTHOR", "COMMITTER")},
                **{f"GIT_{who}_DATE": "2026-01-01T00:00:00Z" for who in ("AUTHOR", "COMMITTER")},
            }
            subprocess.run(["git", "init", "--quiet", "--initial-branch=main", root], env=env, check=True)
            for name, content in self.files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
                path.chmod(0o755 if content.startswith("#!") else 0o644)
            return ["\n".join(ask(command, root, env) for command in commands(text)) for _, _, text in self.blocks]


def commands(block: str) -> list[str]:
    return [line.removeprefix("$ ") for line in block.split("\n") if line.startswith("$ ")]


def ask(command: str, root: Path, env: dict[str, str]) -> str:
    shell = ("bash", "-o", "pipefail", "-c", command)
    # With a limit, because a `--fix` that never ends would hold up all the others.
    done = subprocess.run(
        shell, cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False, timeout=60
    )
    said = [f"$ {command}", done.stdout.decode().rstrip("\n"), f"[{done.returncode}]" * (done.returncode != 0)]
    return "\n".join(filter(None, said))


def cases(document: Path) -> list[Case]:
    found: list[Case] = []
    # The sections that are open, with their files. The first stands for what comes before any heading.
    sections: list[tuple[int, Case]] = [(0, Case(document.stem, {}))]
    lines = document.read_text(encoding="utf-8").split("\n")
    number, name = 0, ""
    while number < len(lines):
        line = lines[number]
        if fence := FENCE.match(line):
            end = lines.index(fence[1], number + 1)
            text, (_, case) = "\n".join(lines[number + 1 : end]), sections[-1]
            if fence[2] == "console":
                case.blocks.append((number + 1, end, text))
                if case not in found:
                    found.append(case)
            else:
                assert name, f"{document.name}:{number + 1}: a block needs the name of its file in the line above it"
                case.files[name] = f"{text}\n"
            number, name = end, ""
        elif heading := re.match(r"(#+) (.+)", line):
            while len(sections) > 1 and sections[-1][0] >= len(heading[1]):
                sections.pop()
            title = " › ".join([*(case.title for _, case in sections[2:]), heading[2]])
            sections.append((len(heading[1]), Case(title, dict(sections[-1][1].files))))
        elif line.strip():
            name = named[1] if (named := NAME.search(line)) else ""
        number += 1
    return found


ALL = [(document, case) for document in sorted(FOLDER.glob("**/*.md")) for case in cases(document)]


@pytest.mark.parametrize("case", [pytest.param(case, id=f"{file.stem}: {case.title}") for file, case in ALL])
def test_prints_what_the_case_says(case: Case) -> None:
    for (_, _, expected), actual in zip(case.blocks, case.run(), strict=True):
        assert actual == expected


def update(document: Path) -> None:
    lines = document.read_text(encoding="utf-8").split("\n")
    blocks = [each for case in cases(document) for each in zip(case.blocks, case.run(), strict=True)]
    for (start, end, _), actual in sorted(blocks, reverse=True):
        lines[start:end] = actual.split("\n")
    document.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    with ThreadPoolExecutor() as pool:
        list(pool.map(update, [Path(name) for name in sys.argv[1:]] or sorted(FOLDER.glob("**/*.md"))))
