"""Comparison of a flight with the limits that its mission declares."""

from __future__ import annotations

import math
from typing import Any

import pytest

from mission_dt.mission.geometry import LocalFrame
from mission_dt.mission.spec import Limits
from mission_dt.model import M_PER_DEG
from mission_dt.record.format import TrueState
from mission_dt.sitl.limits import Observed, observe

FRAME = LocalFrame(-30.0, -51.0)
LIMITS = Limits(
    position_error_m=3.0,
    speed_mps=12.0,
    drift_mps=5.0,
    altitude_error_m=3.0,
    vertical_rate_mps=3.0,
    velocity_error_mps=0.5,
    acceleration_mps2=7.0,
)


def degrees(east: float, north: float) -> tuple[float, float]:
    scale = M_PER_DEG * math.cos(math.radians(-30.0))
    return -30.0 + north / M_PER_DEG, -51.0 + east / scale


def states(acceleration: float) -> list[TrueState]:
    """Four seconds to the east with constant acceleration."""
    result = []
    for i in range(201):
        t = i * 0.02
        lat, lon = degrees(acceleration * t * t / 2, 0.0)
        result.append(
            TrueState(t, lat, lon, 20.0, 0.0, acceleration * t, 0.0, -1.0)
        )
    return result


def report(t: float, east: float, up: float, speed: float) -> dict[str, Any]:
    lat, lon = degrees(east, 0.0)
    yaw = math.pi / 2  # to the east, so "ahead" is the speed to the east
    return {
        "t_meas": t,
        "gps": [lat, lon, up],
        "att": [0.0, 0.0, yaw],
        "vel": [speed, 0.0, 0.0],
    }


def test_motion_and_errors_of_a_flight() -> None:
    seen = observe(
        states(2.0),
        [report(1.01, 1.0201 + 0.5, 21.0, 2.02), report(9.0, 0, 0, 0)],
        FRAME,
    )
    assert seen.level_rate_mps == pytest.approx(8.0)
    assert seen.vertical_rate_mps == pytest.approx(1.0)
    assert seen.acceleration_mps2 == pytest.approx(2.0)
    assert seen.position_error_m == pytest.approx(0.5, abs=1e-3)
    assert seen.altitude_error_m == pytest.approx(1.0)
    assert seen.velocity_error_mps == pytest.approx(0.0, abs=1e-6)


def test_report_beside_a_late_state_is_not_compared() -> None:
    late = states(2.0)
    del late[50:54]
    wrong = report(1.03, 50.0, 90.0, 9.0)
    assert observe(late, [wrong], FRAME).position_error_m == 0.0
    assert observe(states(2.0), [wrong], FRAME).position_error_m > 40.0


def test_limits_that_were_passed_are_named() -> None:
    fine = Observed(17.0, 3.0, 7.0, 3.0, 3.0, 0.5)
    assert fine.over(LIMITS, surface=False) == ()
    bad = Observed(17.1, 3.1, 7.1, 3.1, 3.1, 0.6)
    assert set(bad.over(LIMITS, surface=False)) == set(bad.__dict__)
    assert "altitude_error_m" not in bad.over(LIMITS, surface=True)
    boat = Limits(position_error_m=3.0, speed_mps=2.5, drift_mps=1.0)
    assert Observed(3.0, 9.0, 9.0, 1.0, 9.0, 9.0).over(boat, True) == ()


def test_one_true_state_is_not_enough() -> None:
    with pytest.raises(ValueError, match="too few"):
        observe(states(1.0)[:1], [], FRAME)
