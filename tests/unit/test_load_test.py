"""Load test and model check: what does not need a simulator."""

from __future__ import annotations

import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("pymavlink")

from experiments import load_test as lt
from experiments import model_check as mc
from mission_dt.bench.records import check_metrics
from mission_dt.bench.spec import load_spec

ROOT = Path(__file__).resolve().parents[2]
SPECS = ROOT / "experiments" / "specs"


def result(factor: float, met: list[bool | None]) -> dict[str, Any]:
    vehicle = {
        "real_time_factor": 1.0,
        "largest_gap_ms": 30.0,
        "late_p99_ms": 5.0,
    }
    return {
        "vehicles": {
            "a": vehicle,
            "b": {**vehicle, "real_time_factor": factor},
        },
        "verdicts": {str(i): {"met": m} for i, m in enumerate(met)},
        "frame_p99_ms": 4.0 * factor,
        "overruns": 1,
        "telemetry_p99_ms": 2.0,
        "cpu_simulators": 0.5,
        "cpu_platform": 0.25,
        "record_mib": 6.0,
    }


def test_summary_gives_the_worst_mission() -> None:
    results = [result(0.97, [True, None]), result(1.0, [False, True])]
    metrics = lt.summarise(results, [0.2, 0.6], 900.0)
    check_metrics(metrics, load_spec(SPECS / "load-test.toml").metric_names)
    assert metrics["real_time_min"] == 0.97
    assert metrics["frame_p99_ms"] == 4.0
    assert metrics["unsettled"] == 1
    assert metrics["violations"] == 1
    assert metrics["overruns"] == 2
    assert metrics["cpu_mean"] == pytest.approx(0.4)
    assert metrics["cpus_simulators"] == 1.0
    empty = lt.summarise(results, [], math.inf)
    assert empty["free_memory_min_mib"] == 0.0


def test_files_of_the_simulators_are_removed(tmp_path: Path) -> None:
    for keep in (True, False):
        mission = tmp_path / str(keep) / "mission-01"
        (mission / "boat1").mkdir(parents=True)
        for name in ("mission.mcap", "result.json"):
            (mission / name).touch()
        lt._clean(mission.parent, keep=keep)
        left = {p.name for p in mission.iterdir()}
        assert left == {"result.json"} | ({"mission.mcap"} if keep else set())


@pytest.mark.parametrize("name", ["load-test.toml", "model-check.toml"])
@pytest.mark.parametrize("quick", [False, True])
def test_specifications(name: str, quick: bool) -> None:
    spec = load_spec(SPECS / name, quick=quick)
    assert spec.configurations()
    for key in ("mission", "routes"):
        if key in spec.parameters:
            assert (ROOT / spec.parameters[key]).exists()


def still(lean: float = 0.0, moved: float = 0.0) -> mc.Observed:
    return mc.Observed(0.0, 0.0, lean, moved)


@pytest.mark.parametrize(
    ("domain", "speed", "seen", "found"),
    [
        ("surface", 0.0, still(), 0),
        ("surface", 1.0, mc.Observed(0.02, 1.05, 0.0, 30.0), 0),
        ("surface", 1.0, still(), 1),
        ("surface", 1.0, mc.Observed(0.0, -1.0, 0.0, 30.0), 1),
        ("aerial", 0.0, still(lean=0.1), 0),
        ("aerial", 0.0, still(lean=9.0, moved=9.0), 2),
        ("aerial", 8.0, still(lean=20.0), 0),
        ("aerial", 8.0, still(lean=1.0), 1),
    ],
)
def test_expectations(
    domain: str, speed: float, seen: mc.Observed, found: int
) -> None:
    assert len(mc.problems(domain, speed, seen)) == found


def test_observation() -> None:
    samples = [
        mc.Sample(t=float(i), east_m=0.0, north_m=0.5 * i, lean_deg=float(i))
        for i in range(5)
    ]
    seen = mc.observe(samples)
    assert seen == mc.Observed(0.0, 0.5, 2.0, 2.0)
    assert seen.drift_mps == 0.5
    with pytest.raises(ValueError, match="too few"):
        mc.observe(samples[:1])


def test_unknown_condition_is_refused() -> None:
    params = {"domain": "surface", "condition": "storm"}
    with pytest.raises(ValueError, match="storm"):
        mc.model_check(params, mc.METHOD, 1)


@pytest.mark.skipif(
    sys.platform == "win32" or shutil.which("bash") is None,
    reason="needs bash",
)
@pytest.mark.parametrize(
    ("script", "arguments", "status"),
    [
        ("setup_ardupilot.sh", ["a", "b"], 2),
        ("setup_ardupilot.sh", ["folder"], 3),
        ("run_load_test.sh", ["--other"], 2),
        ("run_load_test.sh", ["--copy-to", "no-such-folder"], 2),
        ("run_load_test.sh", ["--quick"], 3),
    ],
)
def test_scripts_stop_before_changing_anything(
    script: str, arguments: list[str], status: int, tmp_path: Path
) -> None:
    env = {
        **os.environ,
        "HOME": str(tmp_path),
        "MDT_PYTHON": "no-such-python",
        "MDT_ARDUPILOT": str(tmp_path / "bin"),
    }
    done = subprocess.run(
        ["bash", str(ROOT / "scripts" / script), *arguments],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == status, done.stderr
    assert list(tmp_path.iterdir()) == []
