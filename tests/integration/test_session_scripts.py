"""The session scripts run a specification and close a batch.

The trial fails when the output is buffered: session.log must show each
trial as it ends.

``scripts/run_session.sh`` and ``scripts/finish_batch.sh`` drive the
baseline sessions of ADR 0004. They need bash and taskset, so these tests
run on Linux only.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import textwrap
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"

pytestmark = pytest.mark.skipif(
    sys.platform == "win32"
    or shutil.which("bash") is None
    or shutil.which("taskset") is None,
    reason="needs bash and taskset (Linux)",
)

TRIAL_MODULE = """
import sys

from mission_dt.bench.records import TrialOutput

def trial(params, method, seed):
    if not sys.stdout.write_through:
        raise RuntimeError("the runner's output is buffered")
    return TrialOutput(metrics={"value": float(params["n"] * seed)})
"""

SPEC = """
[experiment]
id = "SES"
trial = "session_trials_for_test:trial"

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


def environment(tmp_path: Path, **extra: str) -> dict[str, str]:
    env = dict(os.environ)
    env.update(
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
    env.pop("PYTHONUNBUFFERED", None)  # the script itself must ask for it
    env.update(extra)
    return env


def run_script(
    name: str, args: list[str], env: dict[str, str]
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(SCRIPTS / name), *args],
        env=env,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )


@pytest.fixture
def spec(tmp_path: Path) -> Path:
    (tmp_path / "session_trials_for_test.py").write_text(
        textwrap.dedent(TRIAL_MODULE), encoding="utf-8"
    )
    path = tmp_path / "spec.toml"
    path.write_text(SPEC, encoding="utf-8")
    return path


def test_sessions_run_and_the_batch_closes(
    tmp_path: Path, spec: Path, broker: None
) -> None:
    batch = tmp_path / "batch"
    env = environment(tmp_path)
    for name in ("s01", "s02"):
        result = run_script(
            "run_session.sh",
            ["--settle", "0", str(batch / name), str(spec)],
            env,
        )
        assert result.returncode == 0, result.stdout + result.stderr
        info = json.loads((batch / name / "session.json").read_text())
        assert info["exit_status"] == 0
        assert info["run_status"] == 0
        assert info["checks_failed"] == 0
        assert info["specs"] == [str(spec)]
        assert len(info["runs"]) == 1
        assert info["runs"][0].startswith("SES/")
        assert (batch / name / "session.log").exists()

    copy = tmp_path / "copy"
    copy.mkdir()
    result = run_script("finish_batch.sh", [str(batch), str(copy)], env)
    assert result.returncode == 0, result.stdout + result.stderr
    text = (batch / "batch.txt").read_text()
    assert "sessions ok: 2 of 2" in text
    assert "archive: ~/mission-dt-batch.zip" in text
    assert text.startswith("batch batch\n")
    # batch.txt does not name the copy's folder, and the archive holds the
    # same batch.txt as the batch folder.
    assert str(copy) not in text
    with zipfile.ZipFile(tmp_path / "mission-dt-batch.zip") as archive:
        packed = next(n for n in archive.namelist() if n.endswith("batch.txt"))
        assert archive.read(packed).decode() == text
    # The session summaries name no folder of the machine.
    summaries = list(batch.glob("sessions-*"))
    assert summaries
    for path in summaries:
        assert str(tmp_path) not in path.read_text(), path
    assert (batch / "sessions-SES.md").exists()
    assert (tmp_path / "mission-dt-batch.zip").exists()
    assert (copy / "mission-dt-batch.zip").exists()


def test_session_stops_when_packages_differ(
    tmp_path: Path, spec: Path
) -> None:
    constraints = tmp_path / "constraints.txt"
    constraints.write_text("paho-mqtt==0.0.1\n", encoding="utf-8")
    env = environment(tmp_path, MDT_CONSTRAINTS=str(constraints))
    out = tmp_path / "batch" / "s01"
    result = run_script(
        "run_session.sh", ["--settle", "0", str(out), str(spec)], env
    )
    assert result.returncode == 11
    info = json.loads((out / "session.json").read_text())
    assert info["exit_status"] == 11
    assert info["runs"] == []


def test_session_usage_errors(tmp_path: Path) -> None:
    env = environment(tmp_path)
    assert run_script("run_session.sh", ["only-out"], env).returncode == 2
    assert (
        run_script(
            "run_session.sh", ["--settle", "x", "out", "spec"], env
        ).returncode
        == 2
    )
    assert run_script("finish_batch.sh", [], env).returncode == 2
