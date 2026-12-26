"""Runs a repository's checks at the same time. Shows how long each took, and the output of those that failed."""

import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

LIMIT = 30


def environment() -> dict[str, str]:
    # uvx puts this package's own tools first. A check has to find the repository's Python and ruff instead.
    # Nothing else changes, not even to keep the colors: with FORCE_COLOR, tests that read a tool's output fail.
    own = str(Path(sys.executable).parent)
    path = [folder for folder in os.environ.get("PATH", "").split(os.pathsep) if folder != own]
    return {**os.environ, "PATH": os.pathsep.join(path)}


def low_power() -> bool:
    """Whether this is a Mac saving its battery, which can double every time."""
    if not shutil.which("pmset"):
        return False
    settings = subprocess.run(["pmset", "-g"], capture_output=True, text=True, check=False).stdout
    return re.search(r"lowpowermode\s+1\b", settings) is not None


def run_checks(runner: str, checks: list[str], limit: int) -> int:
    signal.signal(signal.SIGINT, signal.SIG_DFL)  # Ctrl-C stops it without a traceback.
    stages: list[list[str]] = [[]]
    for name in checks:
        if name == "then":
            stages.append([])
        else:
            stages[-1].append(name)

    env = environment()
    took: dict[str, float] = {}

    def check(name: str) -> tuple[str, bool, str]:
        started = time.monotonic()
        command = shlex.split(f"{runner} {name}")
        if not shutil.which(command[0], path=env["PATH"]):
            took[name] = 0
            return name, False, f"{command[0]} is not installed"
        done = subprocess.run(
            command,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            check=False,
        )
        took[name] = time.monotonic() - started
        return name, done.returncode == 0, done.stdout.rstrip()

    began = time.monotonic()
    width = max(map(len, checks))
    for stage in filter(None, stages):
        failed = []
        with ThreadPoolExecutor(len(stage)) as pool:
            for finished in as_completed([pool.submit(check, name) for name in stage]):
                name, passed, output = finished.result()
                print(f"{'✓' if passed else '✗'} {name:{width}} {took[name]:5.1f}s", flush=True)
                if not passed:
                    failed.append(name)
                    print(f"{output}\n", flush=True)
        if failed:
            print(f"✗ Failed: {', '.join(failed)}")
            return 1

    total = time.monotonic() - began
    print(f"✓ Passed in {total:.0f}s")
    # Nobody waits in front of CI, and its computers are slower.
    if total <= limit or os.environ.get("CI"):
        return 0
    if low_power():
        print(
            f"⚠ That is over {limit}s, but this Mac is in Low Power Mode, which can double the time. "
            "Measure again without it before changing anything."
        )
        return 0
    slowest = sorted(took, key=lambda name: took[name], reverse=True)[:3]
    print(
        f"⚠ That is over {limit}s, too long to run after every change. The slowest: "
        f"{', '.join(f'{name} {took[name]:.0f}s' for name in slowest)}. Make them faster, or leave one to check."
    )
    return 0
