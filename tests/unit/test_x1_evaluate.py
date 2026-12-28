"""Conditions, tests and summary of the evaluation of X1."""

from __future__ import annotations

import math
import statistics
from pathlib import Path
from typing import Any

import pytest

from experiments.x1 import evaluate, findings
from experiments.x1.conditions import (
    CONDITIONS,
    EARLIEST_S,
    RECEIVER_CEP_M,
    Condition,
    errors_of,
    link_of,
    mission_for,
    outages,
)
from mission_dt.mission import load_mission
from mission_dt.mission.spec import MissionSpec
from mission_dt.monitor import FAILS, HOLDS, UNKNOWN, Report

ROOT = Path(__file__).resolve().parents[2]
LARGEST = {
    "boat": {"level_rate_mps": 3.0, "vertical_rate_mps": 0.0},
    "quadcopter": {"level_rate_mps": 9.0, "vertical_rate_mps": 2.0},
}


@pytest.fixture(scope="module")
def mission() -> MissionSpec:
    return load_mission(ROOT / "configs" / "missions" / "x1.toml")


def content(
    block: str = "planned", during: bool = True, start: float = 100.0
) -> dict[str, Any]:
    """Return the result of a flight whose group 2 leaves its area at 50 s."""
    outage = {"during_violation": during, "share": 0.4, "start_s": start}
    when = {"vehicles": ["g2-quad2"], "start_s": 50.0, "end_s": 60.0}
    vehicles = [f"g{g}-{v}" for g in (1, 2, 3) for v in ("boat1", "quad2")]
    planned = [None, "area-returns", None]
    return {
        "flight": {
            "id": "p-001",
            "seed": 7,
            "block": block,
            "kinds": planned if block == "planned" else None,
        },
        "groups": {g: {"outage": outage} for g in ("g1", "g2", "g3")},
        "result": {
            "duration_s": 300.0,
            "vehicles": {v: {"observed": {}} for v in vehicles},
            "verdicts": {"g2-area": {"when": [when]}},
        },
    }


# ------------------------------------------------------------- conditions
def test_the_plan_has_13_conditions_and_eleven_more() -> None:
    names = [c.name for c in CONDITIONS]
    assert len(set(names)) == len(names) == 24
    assert sum(c.precise for c in CONDITIONS) == 9
    broken = {c.name for c in CONDITIONS if not c.assumptions_hold}
    receivers = {"receiver", "receiver-fast", "receiver-slow"}
    assert broken == receivers | {"rates-75", "rates-50"}
    assert {c.name for c in CONDITIONS if c.extra} == receivers - {"receiver"}


def test_violation_starts_during_the_outage_of_its_group() -> None:
    starts = outages(content(), 5.0)
    assert starts == {"g1": 100.0, "g2": 50.0 - 0.4 * 5.0, "g3": 100.0}
    assert outages(content(during=False), 5.0)["g2"] == 100.0
    # The random block never looks at the violations.
    assert outages(content(block="random"), 5.0)["g2"] == 100.0


def test_outage_stays_inside_the_mission() -> None:
    assert outages(content(start=299.0), 15.0)["g1"] == 285.0
    assert outages(content(start=1.0), 15.0)["g1"] == EARLIEST_S


def test_link_cuts_only_the_vehicles_of_the_group() -> None:
    link = link_of(Condition("x", loss=0.1, outage_s=5.0), content())
    assert link.up.p == 0.1
    assert [p.vehicles for p in link.partitions] == [(0, 1), (2, 3), (4, 5)]
    assert link.partitions[1].window.start_s == 48.0
    assert not link_of(Condition("x"), content()).active


def test_limits_of_each_condition(mission: MissionSpec) -> None:
    by_name = {c.name: c for c in CONDITIONS}
    declared = mission_for(by_name["loss-0"], mission)
    boat = declared.vehicles["g1-boat1"].limits
    assert (boat.altitude_error_m, boat.vertical_rate_mps) == (0.5, 0.5)
    assert boat.position_error_m == 3.0
    quad = mission_for(by_name["loss-0-precise"], mission)
    assert quad.vehicles["g1-quad1"].limits.position_error_m == 0.5
    clock = mission_for(by_name["clock-error"], mission)
    assert clock.vehicles["g1-boat1"].limits.clock_error_s == 0.1
    low = mission_for(by_name["rates-50"], mission, LARGEST)
    assert low.vehicles["g1-quad1"].limits.horizontal_rate_mps == 4.5
    assert low.vehicles["g1-boat1"].limits.horizontal_rate_mps == 1.5
    with pytest.raises(ValueError, match="largest speeds"):
        mission_for(by_name["rates-50"], mission)


def test_errors_are_the_same_for_every_method() -> None:
    clock = Condition("x", clock_error=True)
    report = Report(10.0, 1, 0.0, 0.0, 0.0)
    shifts = set()
    for _ in range(2):
        change = errors_of(clock, 7)
        assert change is not None
        shifts.add((change("a", report).tau, change("b", report).tau))
    assert len(shifts) == 1
    ((first, second),) = shifts
    assert first != second
    assert max(abs(first - 10), abs(second - 10)) <= 0.1
    assert errors_of(Condition("x"), 7) is None


@pytest.mark.parametrize("memory_s", [15.0, 60.0, 1259.0])
def test_half_of_the_receiver_errors_are_within_the_cep(
    memory_s: float,
) -> None:
    receiver = Condition("x", receiver_s=memory_s)
    distances = []
    for seed in range(400):
        change = errors_of(receiver, seed)
        assert change is not None
        moved = change("a", Report(50.0, 1, 0.0, 0.0, 0.0))
        distances.append(math.hypot(moved.east, moved.north))
        # It changes slowly: a jump would look like a broken assumption.
        later = change("a", Report(50.1, 2, 0.0, 0.0, 0.0))
        step = math.hypot(later.east - moved.east, later.north - moved.north)
        assert step < 0.5
    assert statistics.median(distances) == pytest.approx(
        RECEIVER_CEP_M, rel=0.15
    )


@pytest.mark.parametrize("memory_s", [15.0, 60.0])
def test_receiver_errors_lose_their_memory(memory_s: float) -> None:
    """After that time, 1/e of the correlation is left."""
    receiver = Condition("x", receiver_s=memory_s)
    before, after = [], []
    for seed in range(4000):
        change = errors_of(receiver, seed)
        assert change is not None
        first = change("a", Report(20.0, 1, 0.0, 0.0, 0.0))
        later = change("a", Report(20.0 + memory_s, 2, 0.0, 0.0, 0.0))
        before += [first.east, first.north]
        after += [later.east, later.north]
    assert statistics.correlation(before, after) == pytest.approx(
        math.exp(-1), abs=0.04
    )


# ------------------------------------------------------------------ tests
def test_upper_limit_is_the_one_of_the_plan() -> None:
    assert findings.upper_limit(0, 500) == pytest.approx(0.00597, abs=1e-5)
    assert findings.upper_limit(0, 100) == pytest.approx(0.0295, abs=1e-4)
    assert findings.upper_limit(3, 100) == pytest.approx(0.0757, abs=1e-4)
    assert findings.upper_limit(5, 5) == 1.0


def test_sign_flip_and_holm() -> None:
    assert findings.sign_flip([1.0] * 20) < 0.001
    assert findings.sign_flip([1.0, -1.0] * 10) > 0.5
    assert findings.holm([0.01, 0.04, 0.03]) == pytest.approx(
        [0.03, 0.06, 0.06]
    )


# ----------------------------------------------------------------- report
def judged(
    number: int, calm_s: dict[str, float], block: str = "planned"
) -> dict[str, Any]:
    """One flight, with the violated time shown as satisfied by method."""
    runs = []
    for condition in CONDITIONS:
        for method in condition.methods:
            seconds = {
                "asked_s": 10.0,
                "unknown_s": 4.0 if method == "complete_data" else 1.0,
                "violated_s": 5.0,
                "told_s": 0.0,
                "false_calm_s": calm_s.get(method, 0.0),
                "false_alarm_s": 0.0,
            }
            runs.append(
                {
                    "condition": condition.name,
                    "method": method,
                    "wrong": 0,
                    "whole": {"g1-area": seconds},
                    "outage": {"g1-area": seconds},
                    "outages": {"g1": [1.0, 6.0]}
                    if condition.outage_s
                    else {},
                    "violations": [
                        {"objective": "g1-area", "group": "g1", "final": final}
                        for final in (FAILS, UNKNOWN)
                    ],
                    "reasons": {"OLD_DATA": 3.0, "NEAR_LIMIT": 1.0},
                    "alarm": [],
                }
            )
    kinds = ["area-returns", None, None] if block == "planned" else None
    flight = {"id": f"p-{number:03}", "block": block, "kinds": kinds}
    return {"flight": flight, "code": "abc", "runs": runs}


def test_report_compares_flight_by_flight() -> None:
    flights = [judged(i, {"last_report": 1.0 + i % 3}) for i in range(12)]
    flights += [judged(99, {}, "calibration"), judged(1, {}, "random")]
    text = findings.report(flights)
    assert "Calibration flights, not used here: 1" in text
    assert "## Planned block: 12 flights" in text
    assert "## Random block: 1 flights" in text
    assert "| outage-5 | yes | 12 | 0 | 22.09% | 0 |" in text
    assert "| outage-5 | 0.0 | 40.0 | 0.0 | 0.0 | 0.0 |" in text
    assert "| twin less complete_data | 12 | -30.0 [-30.0, -30.0]" in text
    assert "| area-returns | 12 / 0 / 0 |" in text
    assert "| outage-5 | 0% | 0% | 75% | 25% |" in text
    assert HOLDS == 1


def test_report_refuses_to_mix_code() -> None:
    other = dict(judged(2, {}), code="def")
    with pytest.raises(ValueError, match="different code"):
        findings.report([judged(1, {}), other])
    assert findings.report([]) == "No flight was judged yet."


# ---------------------------------------------------------------- command
def test_run_goes_on_from_the_flights_already_judged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Any
) -> None:
    campaign, out = tmp_path / "main", tmp_path / "out"
    for name in ("results", "records"):
        (campaign / name).mkdir(parents=True)
    out.mkdir()
    for name in ("p-001", "p-002", "p-003"):
        done = content()
        done["result"]["vehicles"] = {}
        evaluate.write_json(campaign / "results" / f"{name}.json.gz", done)
    (campaign / "records" / "p-001.mcap").touch()
    (campaign / "records" / "p-002.mcap").touch()
    digest = {"code": evaluate.code_digest()}
    evaluate.write_json(out / "p-001.json.gz", digest)
    assert evaluate.main(["run", str(campaign), str(out)]) == 2
    assert "evaluate calibrate" in capsys.readouterr().err
    (out / "calibration").mkdir()
    evaluate.write_json(out / evaluate.LEARNED, digest)
    asked = []

    class Pool:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            pass

        def __enter__(self) -> Pool:
            return self

        def __exit__(self, *args: object) -> None:
            pass

        def map(self, function: Any, jobs: list[Any]) -> list[str]:
            asked.extend(job[2].name for _, job in jobs)
            return ["p-002"]

    monkeypatch.setattr(evaluate, "ProcessPoolExecutor", Pool)
    assert evaluate.main(["run", str(campaign), str(out)]) == 1
    assert asked == ["p-002.json.gz"]
    shown = capsys.readouterr()
    assert "1 flights, " in shown.out
    assert "p-003: the record is missing" in shown.err
    assert evaluate.main(["run", str(tmp_path / "none"), str(out)]) == 2


def test_largest_speeds_come_from_the_calibration_only() -> None:
    def flight(block: str, speed: float) -> dict[str, Any]:
        observed = {"level_rate_mps": speed, "vertical_rate_mps": 1.0}
        return {
            "flight": {"block": block},
            "result": {"vehicles": {"g1-quad1": {"observed": observed}}},
        }

    found = evaluate.largest_speeds(
        [flight("calibration", 8.0), flight("planned", 12.0)]
    )
    assert found["quadcopter"]["level_rate_mps"] == 8.0
    assert found["boat"]["level_rate_mps"] == 0.0
