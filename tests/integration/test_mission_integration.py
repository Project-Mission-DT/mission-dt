"""Objectives of a declared mission, checked on the running twin."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import pytest

from mission_dt.agents import VirtualAgent, derive_seed
from mission_dt.core import MissionDT
from mission_dt.mission import MissionSpec, load_mission
from mission_dt.mission.objectives import (
    Always,
    Eventually,
    VehicleState,
    holds,
)

pytestmark = pytest.mark.usefixtures("broker")

DURATION_S = 4.0

MISSION = """
schema = 1

[mission]
id = "integration"
duration_s = 10
origin_deg = [-30.0577, -51.1729]
telemetry_period_s = 0.12

[vehicle_classes.boat]
domain = "surface"
position_error_m = 1.0
speed_mps = 2.0
drift_mps = 0.0

[vehicle_classes.plane]
domain = "aerial"
position_error_m = 1.0
speed_mps = 12.0
drift_mps = 0.0
altitude_error_m = 1.0
vertical_rate_mps = 2.0

[[vehicles]]
id = "mo-boat"
class = "boat"

[[vehicles]]
id = "mo-plane"
class = "plane"

# The agents start within 0.001 degrees (111 m) of the origin.
[regions.around]
vertices_deg = [
    [-30.0597, -51.1749], [-30.0597, -51.1709],
    [-30.0557, -51.1709], [-30.0557, -51.1749],
]

[regions.far_away]
vertices_m = [[5000, 5000], [5100, 5000], [5000, 5100]]

[[levels]]
name = "only"
ranking = ["stay", "climb", "leave"]

[objectives.stay]
type = "stay_inside"
scope = "mission"
region = "around"

[objectives.climb]
type = "keep_between"
scope = "vehicle"
vehicle = "mo-plane"
quantity = "altitude"
min = 5

[objectives.leave]
type = "reach"
scope = "mission"
region = "far_away"
together = true
"""


def snapshot(mission: MissionSpec, twin: Any) -> dict[str, VehicleState]:
    states = {}
    for name in mission.vehicles:
        lat, lon, altitude = twin.B[name].p
        east, north = mission.frame.to_local(lat, lon)
        states[name] = VehicleState(east, north, altitude)
    return states


def test_objectives_follow_the_state_of_the_twin(tmp_path: Path) -> None:
    path = tmp_path / "mission.toml"
    path.write_text(MISSION, encoding="utf-8")
    mission = load_mission(path)
    seen: dict[str, list[bool]] = {name: [] for name in mission.objectives}

    def judge(twin: Any) -> None:
        if not set(mission.vehicles) <= set(twin.B):
            return  # no telemetry of some vehicle yet
        states = snapshot(mission, twin)
        for name, objective in mission.objectives.items():
            formula = objective.formula
            assert isinstance(formula, Always | Eventually)
            seen[name].append(holds(formula.condition, states))

    agents = [
        VirtualAgent(
            name,
            domain=vehicle.domain,
            duration_s=DURATION_S + 2,
            seed=derive_seed(3, i),
        )
        for i, (name, vehicle) in enumerate(mission.vehicles.items())
    ]
    time.sleep(1.0)  # registration settle, as in the experiments
    core = MissionDT(on_frame=judge)
    goals = {
        a.aid: (
            mission.frame.lat_deg,
            mission.frame.lon_deg,
            10.0 if a.domain == "aerial" else 0.0,
        )
        for a in agents
    }
    for agent in agents:
        agent.start()
    core.run(DURATION_S, goals=goals)
    for agent in agents:
        agent.join(timeout=10)

    assert len(seen["stay"]) > DURATION_S / core.frame_s / 2
    assert all(seen["stay"])
    assert all(seen["climb"])
    assert not any(seen["leave"])
