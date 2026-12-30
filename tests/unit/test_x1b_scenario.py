"""Flights of X1b: planned violations, forbidden areas and the wind."""

from __future__ import annotations

import json
import tomllib

import pytest

from experiments.x1b.blocks import write
from experiments.x1b.course import FLIGHT, NAVIGATION
from experiments.x1b.plan import LIMIT, FlightPlan, rehearsal_of
from experiments.x1b.scenario import (
    BOAT_ROOM_M,
    GROUPS,
    KINDS,
    Planned,
    broken,
    ideal,
    pair,
)
from experiments.x1b.shape import CIRCULAR, FORMS
from mission_dt.mission import parse_mission
from mission_dt.mission.feasibility import CONTRADICTION, check_mission
from mission_dt.mission.geometry import Region
from mission_dt.sitl.environment import Environment
from mission_dt.sitl.plan import parse_routes


def judged(flight: Planned) -> set[tuple[str, str]]:
    mission = parse_mission(tomllib.loads(flight.mission))
    tracks = flight.tracks
    return broken(ideal(mission, tracks.rows, tracks.battery))


@pytest.mark.parametrize("first", range(0, 18, 3))
def test_each_planned_violation_happens_and_nothing_else(first: int) -> None:
    kinds = tuple(KINDS)[first : first + 3]
    flights = pair(100 + first, "afternoon", kinds, 0, FORMS)
    wanted = {(g, KINDS[k]) for g, k in zip(GROUPS, kinds, strict=True)}
    for flight in flights.values():
        assert judged(flight) == wanted


@pytest.mark.parametrize("kind", ["zone-flight", "zone-navigation"])
def test_forbidden_areas_are_entered_only_on_purpose(kind: str) -> None:
    flights = pair(5, "night", (None, kind, None), 3, FORMS)
    for flight in flights.values():
        areas = flight.about["forbidden_areas"]
        assert [a["group"] for a in areas] == list(GROUPS)
        forbids = NAVIGATION if "navigation" in kind else FLIGHT
        assert areas[1]["forbids"] == [forbids]
        assert judged(flight) == {("g2", "zone")}


def test_pair_shares_wind_and_sizes_but_not_the_shores() -> None:
    flights = pair(9, "morning", None, 2, FORMS)
    a, b = (flights[f].about for f in FORMS)
    assert a["weather"] == b["weather"]
    assert a["place"]["water"]["radius_m"] == b["place"]["water"]["radius_m"]
    assert not a["place"]["water"]["waves"]
    assert b["place"]["water"]["waves"]


@pytest.mark.parametrize("seed", range(4))
def test_boats_of_the_plan_stay_on_water(seed: int) -> None:
    for flight in pair(seed, "afternoon", None, 1, FORMS).values():
        island, water, _ = flight.environment.areas
        for name, rows in flight.tracks.rows.items():
            if "boat" not in name:
                continue
            for _, x, y, z in rows[::5]:
                assert z == 0.0
                assert Region("w", water.vertices).margin((x, y)) > 0
                far = Region("i", island.vertices).margin((x, y))
                assert far <= -BOAT_ROOM_M


def test_files_of_a_flight_can_be_read() -> None:
    flight = pair(3, "night", None, 3, (CIRCULAR,))[CIRCULAR]
    mission = parse_mission(tomllib.loads(flight.mission))
    assert not [
        f for f in check_mission(mission) if f.severity == CONTRADICTION
    ]
    assert len(mission.objectives) == 22 + 3
    order = mission.levels[0].objectives
    assert order[0] == "keep-apart"
    assert all(name.endswith("-zone") for name in order[1:4])
    parse_routes(tomllib.loads(flight.tracks.to_toml()), mission)
    about = json.loads(flight.scenario_text())
    assert Environment.from_data(about["environment"]) == flight.environment
    assert about["profile"]["quadcopter_lean_deg"] == 30.0


def test_flight_depends_only_on_its_seed() -> None:
    plan = rehearsal_of("0" * 32)[0]
    again = pair(plan.seed, plan.period, plan.kinds, plan.zones, FORMS)
    assert write(plan) == again[plan.form]


def near(target: str) -> Planned:
    return write(
        FlightPlan(
            *("l-900c", 1, LIMIT, CIRCULAR, "morning", 0, (None,) * 3),
            *("l-900", 77, target),
        )
    )


@pytest.mark.parametrize(
    "target", ["feasible", "depends", "infeasible as planned"]
)
def test_flights_near_the_limit_get_the_answer_wanted(target: str) -> None:
    flight = near(target)
    assert flight.about["check"]["answer"] == target
    loads = [
        v["mean_load"] for v in flight.about["check"]["vehicles"].values()
    ]
    assert 0.7 < max(loads) < 1.4


def test_bridge_flies_the_mission_of_x1() -> None:
    plan = next(f for f in rehearsal_of("0" * 32) if f.id == "b-001")
    flight = write(plan)
    assert parse_mission(tomllib.loads(flight.mission)).id == "x1"
    assert flight.tracks.conditions["aerial"]["ATC_ANGLE_MAX"] == 30.0
    assert not flight.environment.areas
