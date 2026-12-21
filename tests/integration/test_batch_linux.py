"""The Linux batch driver runs one session per boot and closes the batch.

``scripts/run_batch_linux.sh`` reboots a server before every session
(ADR 0004). These tests replace systemd and the reboot by small scripts
that only record their calls, and simulate each boot by calling
``next``, so they run as an ordinary user on any Linux machine with bash
and taskset.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "run_batch_linux.sh"

pytestmark = pytest.mark.skipif(
    sys.platform == "win32"
    or shutil.which("bash") is None
    or shutil.which("taskset") is None,
    reason="needs bash and taskset (Linux)",
)

TRIAL_MODULE = """
from mission_dt.bench.records import TrialOutput

def trial(params, method, seed):
    return TrialOutput(metrics={"value": float(params["n"] * seed)})
"""

SPEC = """
[experiment]
id = "BAT"
trial = "batch_trials_for_test:trial"

[factors]
n = [1, 2]

[methods]
names = ["only"]

[seeds]
evaluation = [1, 2]

[[metrics]]
name = "value"
unit = "ms"
limit = 100
floor = 1.0
"""

RECORDER = """#!/usr/bin/env bash
echo "$(basename "$0") $*" >> "{calls}"
"""


@pytest.fixture
def spec(tmp_path: Path) -> Path:
    (tmp_path / "batch_trials_for_test.py").write_text(
        textwrap.dedent(TRIAL_MODULE), encoding="utf-8"
    )
    path = tmp_path / "spec.toml"
    path.write_text(SPEC, encoding="utf-8")
    return path


@pytest.fixture
def system(tmp_path: Path) -> dict[str, str]:
    """Environment with recorded systemctl and reboot, in tmp_path."""
    calls = tmp_path / "calls.txt"
    tools = tmp_path / "tools"
    tools.mkdir()
    for name in ("systemctl", "reboot"):
        tool = tools / name
        tool.write_text(RECORDER.format(calls=calls), encoding="utf-8")
        tool.chmod(0o755)
    env = dict(os.environ)
    env.update(
        MDT_BATCH_STATE=str(tmp_path / "var" / "state"),
        MDT_BATCH_LOG=str(tmp_path / "var" / "batch.log"),
        MDT_BATCH_UNIT=str(tmp_path / "etc" / "mission-dt-batch.service"),
        MDT_BATCH_BIN=str(tmp_path / "sbin" / "mission-dt-batch"),
        MDT_BATCH_SYSTEMCTL=str(tools / "systemctl"),
        MDT_BATCH_REBOOT=str(tools / "reboot"),
        MDT_BATCH_ALLOW_NONROOT="1",
        MDT_BATCH_RUN_AS_SELF="1",
        MDT_PYTHON=sys.executable,
        MDT_CONSTRAINTS="none",
        MDT_ALLOW_DIRTY="1",
        HOME=str(tmp_path),
        PYTHONPATH=os.pathsep.join(
            p
            for p in (str(tmp_path), str(ROOT), os.environ.get("PYTHONPATH"))
            if p
        ),
    )
    return env


def batch(
    args: list[str], env: dict[str, str]
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(SCRIPT), *args],
        env=env,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )


def calls(tmp_path: Path) -> list[str]:
    path = tmp_path / "calls.txt"
    if not path.exists():
        return []
    return path.read_text(encoding="utf-8").splitlines()


def start_args(tmp_path: Path, spec: Path, sessions: int) -> list[str]:
    return [
        "start",
        "--sessions",
        str(sessions),
        "--settle",
        "0",
        "--tag",
        "test",
        "--batch-dir",
        str(tmp_path / "batch"),
        "--no-reboot-now",
        str(spec),
    ]


def test_one_session_per_boot_then_the_batch_closes(
    tmp_path: Path, spec: Path, system: dict[str, str], broker: None
) -> None:
    result = batch(start_args(tmp_path, spec, 2), system)
    assert result.returncode == 0, result.stdout + result.stderr
    unit = Path(system["MDT_BATCH_UNIT"]).read_text(encoding="utf-8")
    assert "Type=simple" in unit
    assert f"ExecStart=/bin/bash {system['MDT_BATCH_BIN']} next" in unit
    assert os.access(system["MDT_BATCH_BIN"], os.X_OK)
    assert calls(tmp_path) == [
        "systemctl daemon-reload",
        "systemctl enable mission-dt-batch.service",
    ]

    # First boot: session s01, then a reboot.
    result = batch(["next"], system)
    assert result.returncode == 0, result.stdout + result.stderr
    assert calls(tmp_path)[-1] == "reboot "
    info = json.loads(
        (tmp_path / "batch" / "s01" / "session.json").read_text()
    )
    assert info["exit_status"] == 0
    assert info["settle_s"] == 0

    # Second boot: session s02, then the batch closes without a reboot.
    result = batch(["next"], system)
    assert result.returncode == 0, result.stdout + result.stderr
    assert calls(tmp_path).count("reboot ") == 1
    assert calls(tmp_path)[-1] == "systemctl disable mission-dt-batch.service"
    text = (tmp_path / "batch" / "batch.txt").read_text()
    assert "sessions ok: 2 of 2" in text
    assert (tmp_path / "mission-dt-batch.zip").exists()
    assert not Path(system["MDT_BATCH_STATE"]).exists()
    log = Path(system["MDT_BATCH_LOG"]).read_text(encoding="utf-8")
    assert "done: 2 of 2 sessions ended with exit status 0" in log

    # A boot after the batch only disables the service.
    result = batch(["next"], system)
    assert result.returncode == 0
    assert calls(tmp_path)[-1] == "systemctl disable mission-dt-batch.service"
    assert not (tmp_path / "batch" / "s03").exists()
    status = batch(["status"], system)
    assert "no batch in progress; last batch:" in status.stdout


def test_a_failed_session_counts_and_the_batch_goes_on(
    tmp_path: Path, spec: Path, system: dict[str, str]
) -> None:
    constraints = tmp_path / "constraints.txt"
    constraints.write_text("paho-mqtt==0.0.1\n", encoding="utf-8")
    env = dict(system, MDT_CONSTRAINTS=str(constraints))
    assert batch(start_args(tmp_path, spec, 2), env).returncode == 0

    assert batch(["next"], env).returncode == 0
    status = batch(["status"], env)
    assert "next session: 2 of 2" in status.stdout
    assert "sessions with errors so far: 1" in status.stdout
    assert batch(["next"], env).returncode == 0

    text = (tmp_path / "batch" / "batch.txt").read_text()
    assert "s01: exit 11" in text
    assert "sessions ok: 0 of 2" in text
    log = Path(system["MDT_BATCH_LOG"]).read_text(encoding="utf-8")
    assert "done: 0 of 2 sessions ended with exit status 0" in log


def test_an_interrupted_session_is_not_repeated(
    tmp_path: Path, spec: Path, system: dict[str, str]
) -> None:
    assert batch(start_args(tmp_path, spec, 3), system).returncode == 0
    # A power cut during s01: the state already points at s02.
    state = Path(system["MDT_BATCH_STATE"])
    lines = state.read_text(encoding="utf-8").splitlines()
    lines = [line for line in lines if not line.startswith("NEXT=")]
    state.write_text("\n".join([*lines, "NEXT=2"]) + "\n", encoding="utf-8")
    (tmp_path / "batch" / "s01").mkdir(parents=True)

    status = batch(["status"], system)
    assert "next session: 2 of 3" in status.stdout
    assert batch(["stop"], system).returncode == 0
    assert not state.exists()
    assert Path(f"{state}.stopped").exists()
    assert not Path(system["MDT_BATCH_UNIT"]).exists()


def test_start_refuses_bad_input_and_a_second_batch(
    tmp_path: Path, spec: Path, system: dict[str, str]
) -> None:
    assert batch([], system).returncode == 2
    assert batch(["launch"], system).returncode == 2
    for bad in (
        ["start", "--sessions", "0"],
        ["start", "--sessions", "x"],
        ["start", "--settle", "-1"],
        ["start", "--tag", "a/b"],
        ["start", "--unknown"],
    ):
        assert batch(bad, system).returncode == 2, bad
    missing = batch(
        [*start_args(tmp_path, spec, 1)[:-1], "no/such/spec.toml"], system
    )
    assert missing.returncode == 5

    assert batch(start_args(tmp_path, spec, 1), system).returncode == 0
    again = batch(start_args(tmp_path, spec, 1), system)
    assert again.returncode == 3
    assert "a batch is in progress" in again.stderr


@pytest.mark.skipif(
    hasattr(os, "geteuid") and os.geteuid() == 0, reason="runs as root"
)
def test_start_needs_root(
    tmp_path: Path, spec: Path, system: dict[str, str]
) -> None:
    env = dict(system)
    del env["MDT_BATCH_ALLOW_NONROOT"]
    result = batch(start_args(tmp_path, spec, 1), env)
    assert result.returncode == 4
    assert not Path(system["MDT_BATCH_STATE"]).exists()
