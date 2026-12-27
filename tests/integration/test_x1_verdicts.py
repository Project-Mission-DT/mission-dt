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

from experiments.x1 import evaluate
from experiments.x1.conditions import CONDITIONS
from experiments.x1.plan import flights_of
from experiments.x1.scenario import scenario
from mission_dt.mission import load_mission
from mission_dt.mission.judge import judge
from mission_dt.mission.spec import MissionSpec
from mission_dt.monitor.methods import METHODS
from mission_dt.record.format import EVENT_START, RecordHeader, TrueState
from mission_dt.record.reader import MissionRecord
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


def test_every_method_judges_a_flight(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mission = load_mission(MISSION)
    plan = next(f for f in flights_of(SEED) if f.kinds)
    flight = scenario(plan.seed, KINDS)
    tracks = parse_routes(tomllib.loads(flight.to_toml()), mission)
    record = record_of(mission, tracks)
    truth = judge(mission, record.truth, T0)
    assert sum(t.met is False for t in truth.values()) == 3
    content = {
        "flight": {**asdict(plan), "kinds": KINDS},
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
    monkeypatch.setattr(evaluate, "load_record", lambda path: record)
    chosen = [c for c in CONDITIONS if c.name in ("loss-0", "outage-15")]
    judged = evaluate.judge_flight(content, Path("p.mcap"), {}, chosen)
    runs = {(r["condition"], r["method"]): r for r in judged["runs"]}
    assert set(runs) == {(c.name, m) for c in chosen for m in METHODS}
    for condition in chosen:
        assert runs[condition.name, "twin"]["wrong"] == 0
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
