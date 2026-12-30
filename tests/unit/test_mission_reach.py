"""The check of the routes against wind and battery, before a mission."""

from __future__ import annotations

import pytest

from mission_dt.mission.geometry import Point
from mission_dt.mission.reach import (
    DEPENDS,
    FEASIBLE,
    INFEASIBLE,
    Medium,
    Reach,
    battery_allows,
    reach,
    worst,
)

EAST_AT_5 = tuple((float(t), 5.0 * t, 0.0, 30.0) for t in range(61))


def head_wind(mean: float, gust: float) -> Medium:
    def medium(_t: float, _place: Point) -> tuple[Point, Point]:
        return (-mean, 0.0), (-gust, 0.0)

    return medium


@pytest.mark.parametrize(
    ("mean", "gust", "answer"),
    [(3.0, 4.9, FEASIBLE), (3.0, 6.0, DEPENDS), (5.5, 6.0, INFEASIBLE)],
)
def test_three_answers(mean: float, gust: float, answer: str) -> None:
    found = reach("quad1", EAST_AT_5, 10.0, head_wind(mean, gust))
    assert found.answer == answer
    assert found.mean_load == pytest.approx((5.0 + mean) / 10.0)
    assert found.gust_load == pytest.approx((5.0 + gust) / 10.0)
    assert answer in str(found)


def test_wind_from_behind_helps() -> None:
    found = reach("quad1", EAST_AT_5, 10.0, head_wind(-6.0, -9.0))
    assert found.answer == FEASIBLE
    assert found.mean_load == pytest.approx(0.1)


def test_short_hurry_is_only_a_small_delay() -> None:
    rows = [(0.0, 0.0, 0.0, 9.0)]
    for i in range(1, 121):
        speed = 14.0 if 20 < i <= 24 else 2.0  # two seconds too fast
        rows.append((i / 2, rows[-1][1] + speed / 2, 0.0, 9.0))
    found = reach("quad1", rows, 10.0, head_wind(0.0, 0.0))
    assert found.answer == FEASIBLE
    long = [(t, 14.0 * t, 0.0, 9.0) for t in (0.0, 1.0, 2.0, 3.0, 4.0, 5.0)]
    assert reach("quad1", long, 10.0, head_wind(0, 0)).answer == INFEASIBLE


def test_worst_vehicle_answers_for_the_mission() -> None:
    def of(answer: str) -> Reach:
        return Reach("x", answer, 0.0, 0.0, 0.0, 0.0)

    assert worst({"a": of(FEASIBLE), "b": of(DEPENDS)}) == DEPENDS
    assert worst({"a": of(INFEASIBLE), "b": of(DEPENDS)}) == INFEASIBLE


def test_battery_keeps_a_reserve_of_20_percent_or_more() -> None:
    assert battery_allows(14.0 * 60, 18.0 * 60)
    assert not battery_allows(15.0 * 60, 18.0 * 60)
    assert not battery_allows(14.0 * 60, 18.0 * 60, reserve=0.3)
    with pytest.raises(ValueError, match="20% or more"):
        battery_allows(60.0, 600.0, reserve=0.1)
    with pytest.raises(ValueError, match="positive"):
        battery_allows(60.0, 0.0)
