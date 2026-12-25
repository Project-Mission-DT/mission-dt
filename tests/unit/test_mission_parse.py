"""Reading a mission declaration (mission_dt.mission.parse, ADR 0008)."""

from __future__ import annotations

import copy
import tomllib
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from mission_dt.mission import MissionError, load_mission, parse_mission
from mission_dt.mission.geometry import Corridor
from mission_dt.mission.objectives import (
    AllOf,
    Always,
    And,
    Apart,
    AtMost,
    CountAtLeast,
    Eventually,
    Inside,
    Near,
    Not,
    ReachedBefore,
    Respond,
    TimeWindow,
    vehicles_of,
)

ROOT = Path(__file__).resolve().parents[2]
SURVEY = ROOT / "configs" / "missions" / "river-survey.toml"
GROUPS = ROOT / "configs" / "missions" / "three-groups.toml"

Data = dict[str, Any]


@pytest.fixture
def data() -> Data:
    return tomllib.loads(SURVEY.read_text(encoding="utf-8"))


def test_levels_ranks_and_weights() -> None:
    mission = load_mission(SURVEY)
    assert [level.name for level in mission.levels] == [
        "safety",
        "return",
        "survey",
    ]
    safety = mission.in_level(1)
    assert [o.id for o in safety] == [
        "keep-apart",
        "boats-in-river",
        "quads-in-airspace",
    ]
    assert [o.rank for o in safety] == [1, 2, 3]
    assert [o.tied_with_next for o in safety] == [False, True, False]
    for level in mission.levels:
        weights = [o.weight for o in mission.in_level(level.number)]
        assert sum(weights) == pytest.approx(1)
        assert weights == sorted(weights, reverse=True)


def test_scopes_choose_the_vehicles() -> None:
    mission = load_mission(SURVEY)
    formula = {k: o.formula for k, o in mission.objectives.items()}
    assert vehicles_of(formula["keep-apart"]) == tuple(mission.vehicles)
    assert vehicles_of(formula["boats-in-river"]) == ("boat1", "boat2")
    assert vehicles_of(formula["reach-last-waypoint"]) == ("boat1",)
    assert mission.objectives["escort"].target == "survey"


def test_formulas_of_each_type() -> None:
    mission = load_mission(SURVEY)
    formula = {k: o.formula for k, o in mission.objectives.items()}
    apart = formula["keep-apart"]
    assert isinstance(apart, Always)
    assert isinstance(apart.condition, And)
    assert len(apart.condition.parts) == 6  # pairs of 4 vehicles
    escort = formula["escort"]
    assert isinstance(escort, Always)
    assert escort.window.intervals == ((0, 100), (130, 300))
    assert isinstance(escort.condition, And)
    assert escort.condition.parts[0] == And(
        (Apart("boat1", "boat2", 20), Near("boat1", "boat2", 90))
    )


def test_arriving_early_is_a_violation() -> None:
    mission = load_mission(SURVEY)
    place = mission.regions["last_waypoint"]
    formula = mission.objectives["reach-last-waypoint"].formula
    assert formula == AllOf(
        (
            Always(TimeWindow(((0, 60),)), Not(Inside("boat1", place))),
            Eventually(TimeWindow(((60, 240),)), Inside("boat1", place)),
        )
    )


def test_a_tolerance_allows_a_short_departure() -> None:
    mission = load_mission(SURVEY)
    route = mission.regions["route"]
    assert isinstance(route, Corridor)
    formula = mission.objectives["follow-route"].formula
    assert isinstance(formula, AllOf)
    assert [vehicles_of(p) for p in formula.parts] == [("boat1",), ("boat2",)]
    on_route = Inside("boat1", route)
    assert formula.parts[0] == Respond(
        TimeWindow(((0, 300),)), Not(on_route), on_route, 30
    )


def test_each_pair_of_a_formation_has_its_own_tolerance() -> None:
    formula = load_mission(GROUPS).objectives["g1-formation"].formula
    assert isinstance(formula, AllOf)
    assert len(formula.parts) == 4  # the leader with each vehicle
    for part in formula.parts:
        assert isinstance(part, Respond)
        assert part.trigger == Not(part.response)
        assert part.within_s == 20


def test_rules_after_a_low_battery(data: Data) -> None:
    mission = parse_mission(data)
    formula = mission.objectives["low-battery"].formula
    assert isinstance(formula, AllOf)
    assert len(formula.parts) == 8  # one rule and the default, 4 vehicles
    low = AtMost("boat1", "battery", 14)
    past = ReachedBefore("boat1", mission.regions["halfway"], low)
    window = TimeWindow(((0, 300),))
    assert formula.parts[:2] == (
        Respond(
            window,
            And((low, past)),
            Inside("boat1", mission.regions["last_waypoint"]),
            150,
        ),
        Respond(
            window,
            And((low, Not(past))),
            Inside("boat1", mission.regions["base"]),
            120,
        ),
    )
    del data["objectives"]["low-battery"]["rules"]
    mission = parse_mission(data)
    plain = mission.objectives["low-battery"].formula
    assert isinstance(plain, AllOf)
    assert plain.parts[0] == Respond(
        window, low, Inside("boat1", mission.regions["base"]), 120
    )


def test_the_first_rule_that_applies_decides(data: Data) -> None:
    rules = data["objectives"]["low-battery"]["rules"]
    rules.append({"after": "base", "region": "base"})
    formula = parse_mission(data).objectives["low-battery"].formula
    assert isinstance(formula, AllOf)
    assert len(formula.parts) == 12
    second = formula.parts[1]
    assert isinstance(second, Respond)
    assert second.within_s == 120  # the time of the objective, by default
    assert isinstance(second.trigger, And)
    kinds = [type(p) for p in second.trigger.parts]
    assert kinds == [AtMost, Not, ReachedBefore]


def test_three_groups_of_five() -> None:
    mission = load_mission(GROUPS)
    assert len(mission.vehicles) == 15
    assert [len(g.vehicles) for g in mission.groups.values()] == [5, 5, 5]
    assert sum(v.domain == "aerial" for v in mission.vehicles.values()) == 9
    coverage = mission.objectives["g1-coverage"].formula
    assert isinstance(coverage, Always)
    assert isinstance(coverage.condition, CountAtLeast)
    assert coverage.condition.count == 2
    assert len(coverage.condition.parts) == 3


def test_reach_apart_or_together(data: Data) -> None:
    reach = data["objectives"]["reach-last-waypoint"]
    reach.update(scope="group", group="survey")
    del reach["vehicle"], reach["not_before_s"]
    alone = parse_mission(data).objectives["reach-last-waypoint"].formula
    assert isinstance(alone, AllOf)
    assert len(alone.parts) == 4
    reach["together"] = True
    joint = parse_mission(data).objectives["reach-last-waypoint"].formula
    assert isinstance(joint, Eventually)
    assert isinstance(joint.condition, And)
    reach["at_least"] = 2
    some = parse_mission(data).objectives["reach-last-waypoint"].formula
    assert isinstance(some, Eventually)
    assert isinstance(some.condition, CountAtLeast)


def test_vertices_in_degrees(data: Data) -> None:
    lat, lon = data["mission"]["origin_deg"]
    d = 0.001
    data["regions"]["base"] = {
        "vertices_deg": [[lat, lon], [lat, lon + d], [lat + d, lon]]
    }
    region = parse_mission(data).regions["base"]
    assert region.vertices[0] == (0, 0)
    assert region.vertices[2] == pytest.approx((0, 111.32))
    assert region.vertices[1] == pytest.approx((96.35, 0), abs=0.01)


def test_own_weights(data: Data) -> None:
    level = data["levels"][2]
    del level["importance"]
    level["weights"] = [4, 3, 3, 0]
    objectives = parse_mission(data).in_level(3)
    assert [o.weight for o in objectives] == pytest.approx([0.4, 0.3, 0.3, 0])
    assert [o.tied_with_next for o in objectives] == [
        False,
        True,
        False,
        False,
    ]


def test_digest_follows_the_content_only(data: Data) -> None:
    digest = load_mission(SURVEY).digest
    assert parse_mission(dict(reversed(data.items()))).digest == digest
    same = copy.deepcopy(data)
    same["mission"]["duration_s"] = 300.0
    assert parse_mission(same).digest == digest
    data["objectives"]["keep-apart"]["distance_m"] = 21
    assert parse_mission(data).digest != digest


def _table_of(data: Data, path: tuple[str, ...]) -> tuple[Any, Any]:
    """Table that holds the last key of the path, and that key."""
    keys = [int(k) if k.isdigit() else k for k in path]
    table: Any = data
    for key in keys[:-1]:
        table = table[key]
    return table, keys[-1]


def _set(*path: str, value: Any) -> Callable[[Data], None]:
    def change(data: Data) -> None:
        table, key = _table_of(data, path)
        table[key] = value

    return change


def _drop(*path: str) -> Callable[[Data], None]:
    def change(data: Data) -> None:
        table, key = _table_of(data, path)
        del table[key]

    return change


APART = ("objectives", "keep-apart")
REACH = ("objectives", "reach-last-waypoint")
BATTERY = ("objectives", "low-battery")
RULE = (*BATTERY, "rules", "0")
RULE_AGAIN = {"after": "base", "region": "base"}
ROUTE = ("objectives", "follow-route")
ESCORT = ("objectives", "escort")
CAMERA = ("objectives", "camera-altitude")
QUAD = ("vehicle_classes", "quadcopter")


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        (_set("schema", value=2), "schema must be 1"),
        (_set("extra", value=1), "unknown field extra"),
        (_drop("mission", "id"), "missing field mission.id"),
        (_set("mission", "note", value="x"), "mission: unknown field note"),
        (_set("mission", "duration_s", value=0), "duration_s must be above 0"),
        (_set("mission", "duration_s", value=True), "must be a number"),
        (_set("mission", "origin_deg", value=[95, 0]), "latitude"),
        (_set("mission", "origin_deg", value=[1]), "pair of numbers"),
        (_set("vehicles", value=[]), "vehicles must be a list"),
        (_set("vehicles", "0", value=3), "must be a table"),
        (_set("vehicles", "1", "id", value="boat1"), "repeats boat1"),
        (_set("vehicles", "0", "class", value="tank"), "undeclared class"),
        (_set(*QUAD, "domain", value="land"), "must be one of"),
        (_drop(*QUAD, "altitude_error_m"), "missing field vehicle_classes.qu"),
        (_set(*QUAD, "speed_mps", value=-1), "must be at least 0"),
        (_set(*QUAD, "velocity_error_mps", value=1), "declared together"),
        (
            _set(*QUAD, "signals", "altitude", value={}),
            "altitude is not a signal",
        ),
        (_set("groups", "survey", "leader", value="boat9"), "of the group"),
        (_set("groups", "survey", "vehicles", value=["x"]), "undeclared x"),
        (
            _set("groups", "other", value={"vehicles": ["boat1"]}),
            "in groups survey and other",
        ),
        (_set("regions", "base", value={}), "needs one of vertices_m"),
        (
            _set("regions", "base", "vertices_m", value=[[0, 0], [1, 1]]),
            "at least 3 vertices",
        ),
        (_set("regions", "base", "path_m", value=[[0, 0]]), "needs one of"),
        (
            _set("regions", "route", "path_m", value=[[0, 0]]),
            "at least 2 points",
        ),
        (_set("regions", "route", "width_m", value=0), "must be above 0"),
        (_drop("regions", "route", "width_m"), "missing field regions.route"),
        (_set("regions", "base", "width_m", value=9), "unknown field width_m"),
        (_set("levels", "1", "ranking", value=["ghost"]), "undeclared: ghost"),
        (
            _set("levels", "1", "ranking", value=["keep-apart"]),
            "ranked in two levels",
        ),
        (
            _set("levels", "0", "ranking", value=["escort", "escort"]),
            "repeats escort",
        ),
        (_set("levels", "0", "importance", value=["much"]), "2 answers"),
        (
            _set("levels", "0", "importance", value=["much", "huge"]),
            "must be one of equal",
        ),
        (_set("levels", "0", "weights", value=[1, 1, 1]), "not both"),
        (
            _set("levels", "1", "weights", value=[1, 1]),
            "must hold 1 numbers",
        ),
        (
            _set("objectives", "spare", value={"type": "reach"}),
            "spare is not in any level",
        ),
        (_set(*APART, "type", value="fly"), "type must be one of"),
        (_set(*APART, "scope", value="fleet"), "scope must be one of"),
        (_set(*APART, "distance_m", value=0), "must be above 0"),
        (_set(*APART, "pairs", value="leader"), "group with a leader"),
        (_set(*APART, "windows_s", value=[[0, 999]]), "inside the mission"),
        (_set(*APART, "windows_s", value=[[9, 9]]), "inside the mission"),
        (_set(*APART, "region", value="base"), "unknown field region"),
        (_set(*REACH, "vehicle", value="boat9"), "undeclared boat9"),
        (_set(*REACH, "region", value="moon"), "undeclared moon"),
        (_set(*REACH, "deadline_s", value=400), "after the mission ends"),
        (_set(*REACH, "windows_s", value=[[0, 9]]), "not both"),
        (_set(*REACH, "not_before_s", value=240), "must be below 240"),
        (_set(*ROUTE, "tolerance_s", value=0), "must be above 0"),
        (_set(*APART, "tolerance_s", value=5), "unknown field tolerance_s"),
        (_set(*RULE, "after", value="moon"), "undeclared moon"),
        (_set(*RULE, "speed", value=1), "rules[1]: unknown field speed"),
        (
            _set(*BATTERY, "rules", value=[RULE_AGAIN, RULE_AGAIN]),
            "rules[2].after repeats base",
        ),
        (_set(*REACH, "together", value=1), "true or false"),
        (_set(*REACH, "at_least", value=2), "must be 1 to 1"),
        (_set(*REACH, "at_least", value=1.0), "whole number"),
        (_set(*BATTERY, "above", value=3), "below or above"),
        (_set(*BATTERY, "quantity", value="fuel"), "not declared for boat1"),
        (_set(*ESCORT, "min_distance_m", value=90), "below the maximum"),
        (_set(*ESCORT, "group", value="g9"), "undeclared g9"),
        (
            _set(*ESCORT, "maneuvers_s", value=[[0, 300]]),
            "no time in formation",
        ),
        (_set(*CAMERA, "min", value=50), "must be below max"),
        (_set(*CAMERA, "domain", value="land"), "must be one of"),
    ],
)
def test_invalid_declarations(
    data: Data, change: Callable[[Data], None], problem: str
) -> None:
    change(data)
    with pytest.raises(MissionError) as error:
        parse_mission(data)
    assert problem in str(error.value)


def test_keep_between_needs_a_limit(data: Data) -> None:
    del data["objectives"]["camera-altitude"]["min"]
    parse_mission(data)
    del data["objectives"]["camera-altitude"]["max"]
    with pytest.raises(MissionError, match="needs min, max or both"):
        parse_mission(data)


def test_a_domain_without_vehicles_is_refused(data: Data) -> None:
    data["vehicles"] = data["vehicles"][:2]
    data["groups"]["survey"]["vehicles"] = ["boat1", "boat2"]
    with pytest.raises(MissionError, match="has no vehicle in mission"):
        parse_mission(data)


def test_not_before_and_windows_are_exclusive(data: Data) -> None:
    reach = data["objectives"]["reach-last-waypoint"]
    del reach["deadline_s"]
    reach["windows_s"] = [[60, 90]]
    with pytest.raises(MissionError, match="not_before_s or windows_s"):
        parse_mission(data)


def test_path_in_degrees(data: Data) -> None:
    lat, lon = data["mission"]["origin_deg"]
    data["regions"]["route"] = {
        "path_deg": [[lat, lon], [lat + 0.001, lon]],
        "width_m": 30,
    }
    route = parse_mission(data).regions["route"]
    assert route.margin((5, 50)) == pytest.approx(10)


def test_unreadable_files(tmp_path: Path) -> None:
    with pytest.raises(MissionError, match="cannot read"):
        load_mission(tmp_path / "none.toml")
    broken = tmp_path / "broken.toml"
    broken.write_text("schema = ", encoding="utf-8")
    with pytest.raises(MissionError, match="not valid TOML"):
        load_mission(broken)


def test_the_guide_names_every_type_and_field(data: Data) -> None:
    guide = (ROOT / "doc" / "mission-declaration.md").read_text("utf-8")
    fields = set(data["mission"]) | set(data["levels"][0])
    for table in (
        *data["vehicle_classes"].values(),
        *data["regions"].values(),
    ):
        fields |= set(table)
    for table in data["objectives"].values():
        fields |= set(table) | {table["type"]}
    missing = sorted(f for f in fields if f not in guide)
    assert missing == []
