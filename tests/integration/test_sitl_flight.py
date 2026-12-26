"""A whole mission with simulated autopilots, from start to verdicts.

A small autopilot written for the tests (``fake_autopilot.py``) stands
for ArduPilot, so these tests need no build. With ``MDT_ARDUPILOT`` set
to the folder of the real simulators, one more test flies with them.
"""

from __future__ import annotations

import gc
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("pymavlink")

from experiments import model_check
from mission_dt.bench.records import read_records
from mission_dt.bench.runner import run
from mission_dt.bench.spec import load_spec
from mission_dt.record.reader import load_record
from mission_dt.sitl import flight as flight_module
from mission_dt.sitl.flight import Flight, FlightError, fly, steady_memory

ROOT = Path(__file__).resolve().parents[2]
SPECS = ROOT / "experiments" / "specs"

pytestmark = pytest.mark.skipif(
    not sys.platform.startswith("linux") or not shutil.which("mosquitto"),
    reason="needs Linux and Mosquitto",
)

MISSION = """
schema = 1

[mission]
id = "two-vehicles"
duration_s = 4
origin_deg = [-30.0577, -51.1729]
telemetry_period_s = 0.12

[vehicle_classes.boat]
domain = "surface"
position_error_m = 3.0
speed_mps = 2.5
drift_mps = 1.0

[vehicle_classes.quadcopter]
domain = "aerial"
position_error_m = 3.0
speed_mps = 12.0
drift_mps = 5.0
altitude_error_m = 3.0
vertical_rate_mps = 2.0

[[vehicles]]
id = "boat1"
class = "boat"

[[vehicles]]
id = "quad1"
class = "quadcopter"

[regions.area]
vertices_m = [[-100, -100], [100, -100], [100, 100], [-100, 100]]

[regions.far]
vertices_m = [[200, 200], [300, 200], [300, 300], [200, 300]]

[[levels]]
name = "all"
ranking = ["inside", "visit"]
importance = ["equal"]

[objectives.inside]
type = "stay_inside"
scope = "mission"
region = "area"

[objectives.visit]
type = "reach"
scope = "vehicle"
vehicle = "quad1"
region = "far"
"""

ROUTES = """
[routes.boat1]
points_m = [[0, 0], [4, 0]]

[routes.quad1]
points_m = [[20, 0], [20, 10]]
altitude_m = 10
"""


@pytest.fixture
def fake_simulators(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "bin"
    folder.mkdir()
    script = Path(__file__).with_name("fake_autopilot.py")
    for name in ("ardurover", "arducopter"):
        program = folder / name
        program.write_text(
            f'#!/bin/sh\nexec "{sys.executable}" "{script}" {name} "$@"\n',
            encoding="utf-8",
        )
        program.chmod(0o755)
    monkeypatch.setenv("MDT_ARDUPILOT", str(folder))
    return folder


@pytest.fixture
def files(tmp_path: Path) -> tuple[Path, Path]:
    mission, routes = tmp_path / "mission.toml", tmp_path / "routes.toml"
    mission.write_text(MISSION, encoding="utf-8")
    routes.write_text(ROUTES, encoding="utf-8")
    return mission, routes


def test_flight_is_recorded_and_judged(
    fake_simulators: Path, files: tuple[Path, Path], tmp_path: Path
) -> None:
    result = fly(Flight(*files, folder=tmp_path / "flight", index=6, seed=3))
    assert result["frames"] > 20
    for vehicle in result["vehicles"].values():
        assert vehicle["real_time_factor"] == pytest.approx(1.0, abs=0.1)
        assert vehicle["rejected"] == 0
    assert result["vehicles"]["quad1"]["points_reached"] >= 1
    # a busy test computer may leave a gap, and then there is no verdict
    gap = max(v["largest_gap_ms"] for v in result["vehicles"].values())
    inside, visit = (True, False) if gap < 100 else (None, None)
    assert result["verdicts"]["inside"]["met"] is inside
    assert result["verdicts"]["visit"]["met"] is visit

    record = load_record(tmp_path / "flight" / "mission.mcap")
    assert record.complete
    assert record.header.seed == 3
    assert record.telemetry["boat1"]
    assert record.commands["quad1"]


def test_collector_is_off_only_during_the_mission() -> None:
    assert gc.isenabled()
    with steady_memory():
        assert not gc.isenabled()
    assert gc.isenabled()
    gc.disable()
    try:
        with steady_memory():
            pass
        assert not gc.isenabled()  # as it was before
    finally:
        gc.enable()


def test_recording_ends_before_the_collector_returns(
    fake_simulators: Path,
    files: tuple[Path, Path],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Otherwise its first stop leaves a hole at the end of the record."""
    collecting: list[bool] = []
    stop = flight_module._Crew.stop

    def watched(crew: flight_module._Crew) -> None:
        collecting.append(gc.isenabled())
        stop(crew)

    monkeypatch.setattr(flight_module._Crew, "stop", watched)
    fly(Flight(*files, folder=tmp_path / "flight", index=9))
    assert collecting[0] is False


def test_a_simulator_that_ends_stops_the_flight(
    fake_simulators: Path, files: tuple[Path, Path], tmp_path: Path
) -> None:
    (fake_simulators / "arducopter").write_text(
        "#!/bin/sh\nexit 1\n", encoding="utf-8"
    )
    with pytest.raises(FlightError, match="quad1"):
        fly(Flight(*files, folder=tmp_path / "flight", index=7))


def test_a_broker_that_does_not_start_says_why(
    files: tuple[Path, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    program = tmp_path / "programs" / "mosquitto"
    program.parent.mkdir()
    program.write_text("#!/bin/sh\necho no permission\nexit 1\n", "utf-8")
    program.chmod(0o755)
    monkeypatch.setenv("PATH", str(program.parent), prepend=os.pathsep)
    with pytest.raises(FlightError, match=r"broker .*: no permission"):
        fly(Flight(*files, folder=tmp_path / "flight", index=9))


def test_load_test_trial(
    fake_simulators: Path,
    files: tuple[Path, Path],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MDT_LOAD_FOLDER", str(tmp_path / "flights"))
    text = (SPECS / "load-test.toml").read_text(encoding="utf-8")
    text = text.replace("configs/missions/three-groups.toml", str(files[0]))
    text = text.replace("configs/flights/three-groups.toml", str(files[1]))
    text = text.replace("duration_s = 300.0", "duration_s = 4.0")
    text = text.replace("missions = [1, 2, 4, 6, 8, 10]", "missions = [1, 2]")
    text = text.replace("pause_s = 10.0", "pause_s = 0.0")
    spec_file = tmp_path / "load.toml"
    spec_file.write_text(text, encoding="utf-8")
    folder = run(load_spec(spec_file), tmp_path / "run", progress=None)
    trials = read_records(folder / "trials.jsonl")
    assert [t.error for t in trials] == [None, None]
    for trial, missions in zip(trials, (1, 2), strict=True):
        broken = trial.metrics["violations"] + trial.metrics["unsettled"]
        assert broken >= missions  # nobody visits the far region
    records = list((tmp_path / "flights").rglob("mission.mcap"))
    assert len(records) == 1  # only the flight that ran alone is kept


@pytest.mark.parametrize("domain", ["surface", "aerial"])
def test_model_check_watches_one_vehicle(
    domain: str, fake_simulators: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(model_check, "SETTLE_S", 0.2)
    params = {
        **load_spec(SPECS / "model-check.toml").parameters,
        "domain": domain,
        "watch_s": 0.5,
    }
    calm = {**params, "condition": "calm"}
    assert model_check.model_check(calm, "simulator", 1).notes == {
        "problems": []
    }
    # the small autopilot knows neither wind nor current
    moving = model_check.model_check(
        {**params, "condition": "moving"}, "simulator", 1
    )
    assert moving.metrics["failures"] == 1


def test_run_script_packs_the_results(
    fake_simulators: Path, tmp_path: Path
) -> None:
    """The script runs from start to end with a runner that does little."""
    calls = tmp_path / "python"
    calls.write_text(
        "#!/bin/sh\n"
        'if [ "$2" = "-m" ]; then\n'
        '    while [ "$1" != "--out" ]; do shift; done\n'
        '    for e in A B; do mkdir -p "$2/$e/1"\n'
        '        printf "## Limits\\n\\n- PASS\\n" >"$2/$e/1/report.md"\n'
        "    done\n"
        "else\n"
        f'    exec "{sys.executable}" "$@"\n'
        "fi\n",
        encoding="utf-8",
    )
    calls.chmod(0o755)
    copies = tmp_path / "copies"
    copies.mkdir()
    env = {**os.environ, "HOME": str(tmp_path), "MDT_PYTHON": str(calls)}
    done = subprocess.run(
        ["bash", "scripts/run_load_test.sh", "--copy-to", str(copies)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    out = next(
        line.removeprefix("results: ")
        for line in done.stdout.splitlines()
        if line.startswith("results: ")
    )
    shutil.rmtree(ROOT / out)
    assert done.returncode == 0, done.stdout + done.stderr
    assert len(list(copies.glob("mission-dt-load-*.zip"))) == 1


@pytest.mark.skipif(
    not os.environ.get("MDT_ARDUPILOT"), reason="MDT_ARDUPILOT is not set"
)
def test_flight_with_ardupilot(
    files: tuple[Path, Path], tmp_path: Path
) -> None:
    result = fly(Flight(*files, folder=tmp_path / "flight", index=8))
    assert json.dumps(result)
    assert result["verdicts"]["inside"]["met"] is True
    for vehicle in result["vehicles"].values():
        assert vehicle["real_time_factor"] == pytest.approx(1.0, abs=0.05)
