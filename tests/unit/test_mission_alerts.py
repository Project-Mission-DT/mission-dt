"""Alerts: what was broken, by whom, when and where."""

from __future__ import annotations

import tomllib

import pytest

from mission_dt.mission import parse_mission
from mission_dt.mission.alerts import alerts_of
from mission_dt.mission.judge import judge
from mission_dt.model import M_PER_DEG
from mission_dt.record.format import TrueState

MISSION = """
schema = 1
[mission]
id = "one-boat"
duration_s = 20
origin_deg = [0.0, 0.0]
telemetry_period_s = 0.12
[vehicle_classes.boat]
domain = "surface"
position_error_m = 1.0
speed_mps = 2.0
drift_mps = 1.0
[[vehicles]]
id = "boat1"
class = "boat"
[groups.g1]
vehicles = ["boat1"]
[regions.reef]
vertices_m = [[10, -5], [14, -5], [14, 5], [10, 5]]
[[levels]]
name = "all"
ranking = ["reef"]
[objectives.reef]
type = "stay_outside"
scope = "mission"
region = "reef"
"""


def test_alert_says_who_when_and_where() -> None:
    mission = parse_mission(tomllib.loads(MISSION))
    states = {
        "boat1": [
            TrueState(100 + i / 20, 0.0, i / 20 / M_PER_DEG, 0, 0, 1, 0, 0)
            for i in range(441)
        ]
    }
    truths = judge(mission, states, 100.0)
    (alert,) = alerts_of(mission, truths, states, 100.0)
    assert alert["id"] == 1
    assert alert["type"] == "stay_outside"
    assert alert["vehicles"] == ["boat1"]
    assert alert["groups"] == ["g1"]
    assert alert["level"] == 1
    assert alert["ended"] is True
    assert (alert["start_s"], alert["end_s"]) == pytest.approx((10.0, 14.0))
    assert alert["start"]["boat1"]["east_m"] == pytest.approx(10.0, abs=0.1)
    assert alert["end"]["boat1"]["east_m"] == pytest.approx(14.0, abs=0.1)
    assert alert["source"] == "true state"


def test_no_violation_gives_no_alert() -> None:
    mission = parse_mission(tomllib.loads(MISSION))
    states = {
        "boat1": [
            TrueState(i / 20, 0.0, 0.0, 0, 0, 0, 0, 0) for i in range(441)
        ]
    }
    truths = judge(mission, states, 0.0)
    assert alerts_of(mission, truths, states, 0.0) == []
