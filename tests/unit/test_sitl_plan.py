"""Routes of the simulated vehicles."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

import pytest

from mission_dt.mission import MissionSpec, load_mission
from mission_dt.mission.geometry import Region
from mission_dt.sitl.plan import (
    PlanError,
    load_routes,
    parse_routes,
    to_degrees,
)

ROOT = Path(__file__).resolve().parents[2]
ROUTES = ROOT / "configs" / "flights" / "three-groups.toml"


@pytest.fixture(scope="module")
def mission() -> MissionSpec:
    return load_mission(ROOT / "configs" / "missions" / "three-groups.toml")


@pytest.fixture
def table() -> dict[str, Any]:
    return tomllib.loads(ROUTES.read_text(encoding="utf-8"))


def test_every_vehicle_has_a_route_inside_its_sector(
    mission: MissionSpec,
) -> None:
    routes = load_routes(ROUTES, mission)
    assert list(routes) == list(mission.vehicles)
    for name, route in routes.items():
        sector = mission.regions[f"sector{name[1]}"]
        assert isinstance(sector, Region)
        for lat, lon in route.points_deg:
            assert sector.margin(mission.frame.to_local(lat, lon)) > 0
        assert (route.altitude_m > 0) is ("quad" in name)


def test_degrees_and_metres_agree(mission: MissionSpec) -> None:
    lat, lon = to_degrees(mission, (120.0, -45.0))
    assert mission.frame.to_local(lat, lon) == pytest.approx((120.0, -45.0))


@pytest.mark.parametrize(
    ("points", "heading"),
    [
        ([[0, 0], [0, 10]], 0.0),
        ([[0, 0], [10, 0]], 90.0),
        ([[0, 0], [-10, 0]], 270.0),
    ],
)
def test_heading_points_to_the_second_point(
    mission: MissionSpec,
    table: dict[str, Any],
    points: list[list[float]],
    heading: float,
) -> None:
    table["routes"]["g1-boat1"]["points_m"] = points
    route = parse_routes(table, mission)["g1-boat1"]
    assert route.heading_deg == pytest.approx(heading, abs=1e-6)


@pytest.mark.parametrize(
    ("vehicle", "change", "message"),
    [
        ("g1-boat1", {"points_m": [[0, 0]]}, "at least 2 points"),
        ("g1-boat1", {"points_m": [[0, 0], [1]]}, "route of g1-boat1"),
        ("g1-boat1", {"points_m": [[0, 0], [0, 1e999]]}, "finite"),
        ("g1-boat1", {"altitude_m": 5}, "a boat has altitude 0"),
        ("g1-quad1", {"altitude_m": 0}, "must be positive"),
    ],
)
def test_wrong_routes_are_refused(
    mission: MissionSpec,
    table: dict[str, Any],
    vehicle: str,
    change: dict[str, Any],
    message: str,
) -> None:
    table["routes"][vehicle].update(change)
    with pytest.raises(PlanError, match=message):
        parse_routes(table, mission)


def test_vehicles_and_routes_must_match(
    mission: MissionSpec, table: dict[str, Any]
) -> None:
    table["routes"]["other"] = table["routes"].pop("g1-boat1")
    with pytest.raises(PlanError, match=r"g1-boat1.*other"):
        parse_routes(table, mission)
    with pytest.raises(PlanError, match=r"no \[routes\]"):
        parse_routes({}, mission)


def test_unreadable_file(mission: MissionSpec, tmp_path: Path) -> None:
    with pytest.raises(PlanError, match="cannot read"):
        load_routes(tmp_path / "absent.toml", mission)
