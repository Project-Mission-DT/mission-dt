"""One planned flight of X1 judged from its record by every method.

The vehicles follow their tracks exactly and report without error, so the
flight needs no simulator.
"""

from __future__ import annotations

import tomllib
from dataclasses import asdict
from pathlib import Path
from typing import Any

import pytest

from experiments.x1 import chances, evaluate
from experiments.x1.conditions import CONDITIONS, link_of, mission_for
from experiments.x1.plan import FlightPlan, flights_of
from experiments.x1.scenario import scenario
from mission_dt.mission import load_mission
from mission_dt.mission.judge import judge
from mission_dt.mission.motion import Track
from mission_dt.mission.spec import MissionSpec
from mission_dt.monitor import Report
from mission_dt.monitor.confidence import Cloud
from mission_dt.monitor.methods import METHODS, TWIN, monitor_of
from mission_dt.monitor.replay import replay, truth_of
from mission_dt.monitor.sets import Known
from mission_dt.record.format import EVENT_START, RecordHeader, TrueState
from mission_dt.record.reader import MissionRecord
from mission_dt.record.received import received
from mission_dt.sitl.plan import TimedTrack, parse_routes

ROOT = Path(__file__).resolve().parents[2]
MISSION = ROOT / "configs" / "missions" / "x1.toml"
T0 = 1000.0
SEED = "00112233445566778899aabbccddeeff"
KINDS = ("area-returns", "path-drift", "altitude-high")

pytestmark = pytest.mark.integration


def record_of(mission: MissionSpec, tracks: dict[str, Any]) -> MissionRecord:
    vehicles = {
        v.id: {"domain": v.domain, "kind": v.vehicle_class}
        for v in mission.vehicles.values()
    }
    record = MissionRecord(RecordHeader("x1", "", 1, vehicles))
    record.mission_text = MISSION.read_text(encoding="utf-8")
    record.events = [{"name": EVENT_START, "t": T0}]
    for name, track in tracks.items():
        assert isinstance(track, TimedTrack)
        states, messages = [], []
        for i in range(round(301 / 0.06)):
            t = i * 0.06
            goal, signals = track.goal(t), track.signals_at(t)
            states.append(
                TrueState(
                    *(T0 + t, goal.lat, goal.lon, goal.altitude_m, 0.0),
                    *(goal.east_mps, goal.north_mps, goal.up_mps),
                    signals,
                )
            )
            if i % 2 == 0:
                messages.append(
                    {
                        "seq": i // 2 + 1,
                        "t_pub": T0 + t + 0.01,
                        "t_meas": T0 + t,
                        "gps": [goal.lat, goal.lon, goal.altitude_m],
                        "att": [0.0, 0.0, 0.0],
                        "vel": [goal.north_mps, goal.east_mps, 0.0],
                        "vb": signals.get("battery", 0.0),
                    }
                )
        record.truth[name], record.telemetry[name] = states, messages
    return record


def flight_of(
    mission: MissionSpec,
    plan: FlightPlan,
    kinds: tuple[str | None, ...] | None,
) -> tuple[dict[str, Any], MissionRecord]:
    """Results and record of a flight that followed its tracks."""
    flight = scenario(plan.seed, kinds)
    tracks = parse_routes(tomllib.loads(flight.to_toml()), mission)
    record = record_of(mission, tracks)
    truth = judge(mission, record.truth, T0)
    content = {
        "flight": {**asdict(plan), "kinds": kinds},
        "groups": flight.groups,
        "result": {
            "duration_s": 300.0,
            "vehicles": dict.fromkeys(mission.vehicles),
            "verdicts": {
                n: {"when": [asdict(v) for v in t.violations]}
                for n, t in truth.items()
            },
        },
    }
    return content, record


@pytest.fixture(scope="module")
def mission() -> MissionSpec:
    return load_mission(MISSION)


@pytest.fixture(scope="module")
def planned(mission: MissionSpec) -> tuple[dict[str, Any], MissionRecord]:
    plan = next(f for f in flights_of(SEED) if f.kinds)
    return flight_of(mission, plan, KINDS)


def test_every_method_judges_a_flight(
    mission: MissionSpec,
    planned: tuple[dict[str, Any], MissionRecord],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    content, record = planned
    broken = [
        name
        for name, verdict in content["result"]["verdicts"].items()
        if verdict["when"]
    ]
    assert len(broken) == 3
    monkeypatch.setattr(evaluate, "load_record", lambda path: record)
    monkeypatch.setattr(chances, "ROWS_PER_GROUP", 20)
    chosen = [c for c in CONDITIONS if c.name in ("loss-0", "outage-15")]
    learned = chances.Learned(
        chances.measure(content, record, mission_for(chosen[0], mission, {}))
    )
    judged = evaluate.judge_flight(
        content, Path("p.mcap"), {}, chosen, learned
    )
    runs = {(r["condition"], r["method"]): r for r in judged["runs"]}
    assert set(runs) == {(c.name, m) for c in chosen for m in METHODS}
    for condition in chosen:
        assert runs[condition.name, "twin"]["wrong"] == 0
        assert runs[condition.name, "last_report"]["confidence"] is None
    complete = runs["loss-0", "twin"]
    assert {v["final"] for v in complete["violations"]} == {-1}
    during = {
        method: sum(
            s["false_calm_s"]
            for s in runs["outage-15", method]["outage"].values()
        )
        for method in METHODS
    }
    assert during["twin"] == 0
    assert during["last_report"] > 0
    now = runs["outage-15", "twin"]["confidence"][chances.NOW]
    assert set(now["area"]) == set(chances.WAYS)
    error = {
        way: sum(kind[way]["error"] for kind in now.values() if way in kind)
        for way in chances.WAYS
    }
    assert error[chances.MEASURED] < error[chances.UNIFORM]


class Oracle:
    """Knows where every vehicle is: its only sample is the truth."""

    size = 1

    def __init__(self, tracks: dict[str, Track]) -> None:
        self.tracks = tracks

    def cloud(
        self, vehicle: str, reports: tuple[Report, ...], found: Known, t: float
    ) -> Cloud:
        track = self.tracks[vehicle]
        east, north, altitude = track.at(t)
        others = {name: [track.value(name, t)] for name in track.signals}
        return Cloud([east], [north], {"altitude": [altitude], **others}, 1)


def test_with_the_true_position_the_confidence_is_right(
    mission: MissionSpec, planned: tuple[dict[str, Any], MissionRecord]
) -> None:
    """Checks every formula over time, without the error of a model.

    A violation that starts or ends inside a cell is seen only at its end,
    so a few cases may differ.
    """
    content, record = planned
    condition = next(c for c in CONDITIONS if c.name == "outage-15")
    known = mission_for(condition, mission, {})
    truth = truth_of(mission, record.truth, T0)
    assert truth is not None
    tracks = {
        v: Track.of(v, record.truth[v], mission.frame, T0)
        for v in mission.vehicles
    }
    monitor = monitor_of(TWIN, known)
    watch = chances.Watch(monitor, {"oracle": Oracle(tracks)}, truth)
    seed = content["flight"]["seed"]
    messages = received(record, link_of(condition, content), seed)
    replay(messages, known, monitor, T0, watch=watch)
    watch.finish()
    cases = [(c.said["oracle"], c) for c in watch.cases if c.said["oracle"]]
    assert {c.reading for _, c in cases} == set(chances.READINGS)
    assert {c.met for _, c in cases} == {True, False}
    wrong = [c for said, c in cases if (said > 0.5) != c.met]
    assert len(wrong) <= 0.01 * len(cases)


def test_the_confidence_is_learned_from_the_campaign(
    mission: MissionSpec, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    plans = [f for f in flights_of(SEED) if f.block == "calibration"][:2]
    records = {}
    for name in ("results", "records"):
        (tmp_path / "main" / name).mkdir(parents=True)
    for plan in plans:
        content, records[plan.id] = flight_of(mission, plan, plan.kinds)
        observed = {"level_rate_mps": 9.0, "vertical_rate_mps": 1.5}
        content["result"]["vehicles"] = {
            v: {"observed": observed} for v in mission.vehicles
        }
        target = tmp_path / "main" / "results" / f"{plan.id}.json.gz"
        evaluate.write_json(target, content)
        (tmp_path / "main" / "records" / f"{plan.id}.mcap").touch()

    class Pool:
        """Does the work here, one flight after the other."""

        def __init__(self, *args: object, **options: object) -> None:
            pass

        def __enter__(self) -> Pool:
            return self

        def __exit__(self, *args: object) -> None:
            pass

        map = staticmethod(map)

    monkeypatch.setattr(evaluate, "ProcessPoolExecutor", Pool)
    monkeypatch.setattr(evaluate, "load_record", lambda p: records[p.stem])
    chosen = tuple(c for c in CONDITIONS if c.name == "outage-5")
    monkeypatch.setattr(evaluate, "MAIN", chosen)
    paths = str(tmp_path / "main"), str(tmp_path / "out")
    assert evaluate.main(["calibrate", *paths]) == 0
    content = evaluate.read_json(tmp_path / "out" / evaluate.LEARNED)
    learned = chances.Learned.of(content)
    names = {plan.id for plan in plans}
    assert set(learned.deviations) == {"exact", "announced", "receiver"}
    assert set(learned.deviations["exact"].flights) == names
    assert learned.corrections["exact"][chances.NOW]
    for shares in learned.constants["exact"].values():
        assert all(0 <= share <= 1 for share in shares.values())
    folder = tmp_path / "out" / "calibration" / "counts"
    before = {p: p.stat().st_mtime_ns for p in folder.iterdir()}
    assert len(before) == 2
    assert evaluate.main(["calibrate", *paths]) == 0  # nothing to do again
    assert before == {p: p.stat().st_mtime_ns for p in folder.iterdir()}
