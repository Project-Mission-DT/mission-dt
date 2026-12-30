"""The script of a session of X1b, with a Python that only writes down."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

pytestmark = pytest.mark.skipif(
    not sys.platform.startswith("linux") or not shutil.which("mosquitto"),
    reason="needs Linux and Mosquitto",
)


def session(tmp_path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    python = tmp_path / "python"
    python.write_text(
        "#!/bin/sh\n"
        'echo "$@"\n'
        'if [ "$3" = "new" ]; then mkdir -p "$4"; touch "$4/campaign.json"\n'
        "else exit 10; fi\n",
        encoding="utf-8",
    )
    python.chmod(0o755)
    binaries = tmp_path / "bin"
    binaries.mkdir(exist_ok=True)
    for name in ("ardurover", "arducopter"):
        shutil.copy(python, binaries / name)
    env = {
        **os.environ,
        "MDT_PYTHON": str(python),
        "MDT_ARDUPILOT": str(binaries),
    }
    return subprocess.run(
        ["bash", str(ROOT / "scripts" / "run_x1b.sh"), *args],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_script_creates_the_campaign_once(tmp_path: Path) -> None:
    folder = str(tmp_path / "disk" / "mission-dt-x1b-test")
    missing = session(tmp_path, folder)
    assert missing.returncode == 4
    assert "--seed" in missing.stderr
    first = session(
        *(tmp_path, folder, "--seed", "ab", "--rehearsal", "--settle", "5")
    )
    assert first.returncode == 10
    new, run = first.stdout.splitlines()
    assert new == (
        f"-m experiments.x1b.campaign new {folder} --seed ab --rehearsal"
    )
    assert run == f"-u -m experiments.x1b.campaign run {folder} --settle 5"
    again = session(tmp_path, folder, "--seed", "ab")
    assert "goes on with its own seed" in again.stdout
    assert "campaign new" not in again.stdout


@pytest.mark.parametrize("args", [(), ("--seed", "ab"), ("x", "--other")])
def test_script_refuses_what_it_does_not_know(
    tmp_path: Path, args: tuple[str, ...]
) -> None:
    result = session(tmp_path, *args)
    assert result.returncode == 2
    assert "usage" in result.stderr
