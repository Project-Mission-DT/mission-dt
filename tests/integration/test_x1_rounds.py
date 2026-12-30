"""A round of X1 with small autopilots, and the script of a session."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("pymavlink")
pytest.importorskip("fcntl", reason="the campaign runs on Linux")

from experiments.x1 import rounds
from experiments.x1.scenario import Scenario
from mission_dt.record.reader import load_record

ROOT = Path(__file__).resolve().parents[2]
WAIT = {"surface": {}, "aerial": {"SIM_WIND_SPD": 3.0}}

pytestmark = pytest.mark.skipif(
    not sys.platform.startswith("linux") or not shutil.which("mosquitto"),
    reason="needs Linux and Mosquitto",
)

MISSION = """
schema = 1

[mission]
id = "one-quadcopter"
duration_s = 4
origin_deg = [-30.0577, -51.1729]
telemetry_period_s = 0.12

[vehicle_classes.quadcopter]
domain = "aerial"
position_error_m = 3.0
speed_mps = 12.0
drift_mps = 5.0
altitude_error_m = 3.0
vertical_rate_mps = 12.0
signals.battery = { error = 0.1, rate_per_s = 1.0 }

[[vehicles]]
id = "quad1"
class = "quadcopter"

[[levels]]
name = "all"
ranking = ["battery"]

[objectives.battery]
type = "keep_between"
scope = "mission"
quantity = "battery"
min = 14.0
"""


def flight(volts_at_the_end: float) -> Scenario:
    return Scenario(
        rows={"quad1": ((0.0, 0.0, 0.0, 10.0), (6.0, 12.0, 0.0, 10.0))},
        battery={"quad1": ((0.0, 15.0), (4.0, volts_at_the_end))},
        groups={},
        conditions=WAIT,
    )


@pytest.fixture
def autopilots(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    folder = tmp_path / "bin"
    folder.mkdir()
    script = Path(__file__).with_name("fake_autopilot.py")
    program = folder / "arducopter"
    program.write_text(
        f'#!/bin/sh\nexec "{sys.executable}" "{script}" arducopter "$@"\n',
        encoding="utf-8",
    )
    program.chmod(0o755)
    monkeypatch.setenv("MDT_ARDUPILOT", str(folder))
    mission = tmp_path / "mission.toml"
    mission.write_text(MISSION, encoding="utf-8")
    monkeypatch.setattr(rounds, "MISSION_FILE", mission)


@pytest.mark.usefixtures("autopilots")
def test_round_with_a_flight_that_fails(tmp_path: Path) -> None:
    broken = Scenario({}, {}, {}, WAIT)  # no track for its vehicle
    jobs = [
        rounds.Job("a", 1, flight(15.0)),
        rounds.Job("b", 2, broken),
        rounds.Job("c", 3, flight(13.0)),
    ]
    fine, failed, low = rounds.fly_round(jobs, tmp_path / "air", 4.0)
    assert failed.result is None
    assert "tracks" in failed.error
    assert fine.result is not None
    assert low.result is not None
    record = load_record(tmp_path / "air" / "c" / "mission.mcap")
    assert record.truth["quad1"][-1].signals["battery"] < 14.0
    assert record.telemetry["quad1"][-1]["vb"] < 14.0
    observed = fine.result["vehicles"]["quad1"]["observed"]
    assert observed["position_error_m"] < 3.0
    if low.result["vehicles"]["quad1"]["largest_gap_ms"] < 100:
        verdict = low.result["verdicts"]["battery"]
        assert verdict["met"] is False
        assert verdict["when"][0]["start_s"] == pytest.approx(2.0, abs=0.2)


@pytest.mark.usefixtures("autopilots")
def test_flight_with_its_own_mission_and_environment(tmp_path: Path) -> None:
    lake = [[2.0, -50.0], [500.0, -50.0], [500.0, 50.0], [2.0, 50.0]]
    about = {
        "place": "a lake in the east",
        "environment": {
            "areas": [{"name": "lake", "surface": "water", "vertices": lake}],
            "mean_mps": {"land": 1.0, "water": 4.0},
            "wind_from_deg": 90.0,
        },
    }
    job = rounds.Job(
        *("a", 1, flight(15.0)),
        mission=MISSION.replace("one-quadcopter", "its-own"),
        about=json.dumps(about),
    )
    (outcome,) = rounds.fly_round([job], tmp_path / "air", 4.0)
    assert outcome.result is not None, outcome.error
    assert outcome.result["mission"] == "its-own"
    assert outcome.result["alerts"] == []
    error = outcome.result["vehicles"]["quad1"]["track_error_m"]
    assert 0.0 <= error["p50"] <= error["max"]
    record = load_record(tmp_path / "air" / "a" / "mission.mcap")
    assert json.loads(record.attachments["scenario.json"]) == about
    assert "[tracks.quad1]" in record.attachments["tracks.toml"]
    felt = [e["data"] for e in record.events if e["name"] == "environment"]
    assert [f["surface"] for f in felt] == ["land", "water"]
    assert [f["wind_mps"] for f in felt] == [1.0, 4.0]


def session(tmp_path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run the script with a Python that only writes down its arguments."""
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
        ["bash", str(ROOT / "scripts" / "run_x1.sh"), *args],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_script_creates_the_campaign_once(tmp_path: Path) -> None:
    name = "test-of-the-script"
    folder = ROOT / "results" / "scratch" / "x1" / name
    shutil.rmtree(folder, ignore_errors=True)
    try:
        missing = session(tmp_path, name)
        assert missing.returncode == 4
        assert "--seed" in missing.stderr
        first = session(
            tmp_path, name, "--seed", "ab", "--rehearsal", "--copy-to", "/x"
        )
        assert first.returncode == 10, first.stderr
        new, run = first.stdout.splitlines()
        where = f"results/scratch/x1/{name}"
        assert new.endswith(f"new {where} --seed ab --rehearsal")
        assert run.endswith(f"run {where} --copy-to /x")
        again = session(tmp_path, name, "--seed", "cd", "--settle", "5")
        assert again.returncode == 10
        assert "own seed" in again.stdout
        assert "new" not in again.stdout
    finally:
        shutil.rmtree(folder, ignore_errors=True)


@pytest.mark.parametrize("args", [(), ("--seed", "1"), ("a/b",), ("x", "-z")])
def test_script_explains_its_usage(
    tmp_path: Path, args: tuple[str, ...]
) -> None:
    result = session(tmp_path, *args)
    assert result.returncode == 2
    assert "usage" in result.stderr
