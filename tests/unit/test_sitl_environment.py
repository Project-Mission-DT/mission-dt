"""Wind and current that change with the place and the time."""

from __future__ import annotations

import json
import math

import pytest

from mission_dt.sitl.environment import (
    LAND,
    WATER,
    Area,
    Conditions,
    Environment,
    Gust,
    parameters,
    vector,
)

LAKE = Area("lake", WATER, ((0, 0), (100, 0), (100, 100), (0, 100)))
ISLAND = Area("island", LAND, ((40, 40), (60, 40), (60, 60), (40, 60)))


def environment(**changes: object) -> Environment:
    values = {
        "areas": (ISLAND, LAKE),
        "mean_mps": {LAND: 2.0, WATER: 3.0},
        "wind_from_deg": 90.0,
        **changes,
    }
    return Environment(**values)  # type: ignore[arg-type]


def test_first_area_that_holds_the_place_decides() -> None:
    here = environment()
    assert here.surface((50, 50)) == LAND
    assert here.surface((10, 10)) == WATER
    assert here.surface((500, 500)) == LAND
    assert here.at(0.0, (10, 10)).wind_mps == 3.0
    assert here.at(0.0, (50, 50)).wind_mps == 2.0


def test_gust_rises_stays_and_falls() -> None:
    gust = Gust(10.0, 2.0, 5.0, 4.0, 9.0)
    shares = [gust.share(t) for t in (10, 11, 12, 17, 19, 21, 30)]
    assert shares == pytest.approx([0, 0.5, 1, 1, 0.5, 0, 0])
    here = environment(gusts=(gust,))
    assert here.wind_mps(14.0, WATER) == pytest.approx(9.0)
    assert here.wind_mps(5.0, WATER) == 3.0
    assert here.strongest_mps == 9.0


def test_gust_weaker_than_the_mean_wind_changes_nothing() -> None:
    here = environment(gusts=(Gust(0.0, 1.0, 9.0, 1.0, 2.5),))
    assert here.wind_mps(5.0, WATER) == 3.0
    assert here.wind_mps(5.0, LAND) == pytest.approx(2.5)


def test_directions_are_where_wind_and_current_come_from() -> None:
    assert vector(2.0, 90.0) == pytest.approx((-2.0, 0.0))
    assert vector(2.0, 0.0) == pytest.approx((0.0, -2.0))


def test_wind_pushes_a_boat_as_a_share_added_to_the_current() -> None:
    here = environment(current_mps=0.3, current_from_deg=0.0, leeway=0.04)
    now = here.at(0.0, (10, 10))
    assert now.current_mps == pytest.approx(math.hypot(0.12, 0.3), abs=1e-3)
    east, north = vector(now.current_mps, now.current_from_deg)
    assert (east, north) == pytest.approx((-0.12, -0.3), abs=1e-3)


def test_each_domain_gets_its_own_parameters() -> None:
    old = Conditions(LAND, 2.0, 90.0, 0.3, 10.0)
    new = Conditions(WATER, 3.0, 90.0, 0.3, 10.0)
    assert parameters(new, old, False) == [("SIM_WIND_SPD", 3.0)]
    assert parameters(new, old, True) == []
    assert dict(parameters(new, None, True)) == {
        "SIM_TIDE_DIR": 10.0,
        "SIM_TIDE_SPEED": 0.3,
    }
    assert new.differs(old)
    assert new.differs(None)
    assert not old.differs(Conditions(LAND, 2.05, 90.0, 0.3, 10.5))


def test_environment_survives_json() -> None:
    here = environment(gusts=(Gust(1.0, 2.0, 3.0, 4.0, 5.0),), leeway=0.03)
    assert Environment.from_data(json.loads(here.to_json())) == here


@pytest.mark.parametrize(
    "changes",
    [
        {"mean_mps": {LAND: 1.0}},
        {"mean_mps": {LAND: 1.0, WATER: math.nan}},
        {"leeway": -0.1},
    ],
)
def test_wrong_environment_is_refused(changes: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="must be"):
        environment(**changes)


def test_unknown_surface_is_refused() -> None:
    with pytest.raises(ValueError, match="unknown sand"):
        Area("beach", "sand", ((0, 0), (1, 0), (0, 1)))
