"""Routes of the simulated vehicles."""

from __future__ import annotations

import math
import tomllib
from pathlib import Path
from typing import Any

import pytest

from mission_dt.mission import MissionSpec, load_mission
from mission_dt.mission.geometry import Region
from mission_dt.sitl.plan import (
    PlanError,
    TimedTrack,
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


def tracks(mission: MissionSpec) -> dict[str, Any]:
    """One short track for each vehicle of the mission."""
    table = {}
    for name, vehicle in mission.vehicles.items():
        height = 0.0 if vehicle.domain == "surface" else 20.0
        rows = [[0, 0, 0, height], [10, 0, 5, height], [20, 10, 5, height]]
        table[name] = {"rows": rows}
    return {"tracks": table}


def test_track_gives_place_and_velocity(mission: MissionSpec) -> None:
    track = parse_routes(tracks(mission), mission)["g1-quad1"]
    assert isinstance(track, TimedTrack)
    goal = track.goal(15.0)
    where = mission.frame.to_local(goal.lat, goal.lon)
    assert where == pytest.approx((5.0, 5.0), abs=1e-6)
    assert (goal.east_mps, goal.north_mps) == pytest.approx((1.0, 0.0))
    assert goal.altitude_m == track.altitude_m == 20.0
    assert track.heading_deg == pytest.approx(0.0)
    before, after = track.goal(-1.0), track.goal(99.0)
    assert before.north_mps == after.east_mps == 0.0
    assert mission.frame.to_local(after.lat, after.lon) == pytest.approx(
        (10.0, 5.0), abs=1e-6
    )
    lat, lon = track.points_deg[0]
    assert mission.frame.to_local(lat, lon) == pytest.approx((0.0, 0.0))


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"rows": [[0, 0, 0, 20]]}, "at least 2 rows"),
        ({"rows": [[0, 0, 0], [1, 0, 0]]}, "of 4 numbers"),
        ({"rows": [[0, 0, 0, 20], [0, 1, 0, 20]]}, "times must increase"),
        ({"rows": [[0, 0, 0, 20], [1, "x", 0, 20]]}, "could not convert"),
        ({"rows": [[0, 0, 0, 20], [1, math.inf, 0, 20]]}, "finite"),
        ({"rows": [[0, 0, 0, 20], [1, 0, 0, 0]]}, "must be positive"),
        ({"signals": {"fuel": [[0, 1], [1, 1]]}}, "signals"),
    ],
)
def test_wrong_tracks_are_refused(
    mission: MissionSpec, change: dict[str, Any], message: str
) -> None:
    table = tracks(mission)
    table["tracks"]["g1-quad1"].update(change)
    with pytest.raises(PlanError, match=message):
        parse_routes(table, mission)


def test_boat_on_a_track_stays_on_the_water(mission: MissionSpec) -> None:
    table = tracks(mission)
    table["tracks"]["g1-boat1"]["rows"][1][3] = 1.0
    with pytest.raises(PlanError, match="altitude 0"):
        parse_routes(table, mission)
    table["tracks"]["g1-boat1"] = 3
    with pytest.raises(PlanError, match="must be a table"):
        parse_routes(table, mission)
