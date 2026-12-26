"""The verdict that knows the truth, on cases solved by hand."""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import Any

import pytest

from mission_dt.mission import parse_mission
from mission_dt.mission.geometry import Corridor, LocalFrame, Region
from mission_dt.mission.judge import Truth, judge, judge_formula
from mission_dt.mission.motion import Motion, MotionError, Track
from mission_dt.mission.objectives import (
    Always,
    And,
    Apart,
    AtLeast,
    AtMost,
    CountAtLeast,
    Eventually,
    Inside,
    Not,
    Or,
    ReachedBefore,
    Respond,
    TimeWindow,
)
from mission_dt.model import M_PER_DEG
from mission_dt.record import TrueState

T0 = 1_700_000_000.0
STEP = 0.02
Path = Callable[[float], tuple[float, float, float]]

SQUARE = {"vertices_m": [[-100, -100], [100, -100], [100, 100], [-100, 100]]}
BASE = {"vertices_m": [[-10, -10], [10, -10], [10, 10], [-10, 10]]}
GOAL = {"vertices_m": [[50, -10], [70, -10], [70, 10], [50, 10]]}


def states(
    path: Path,
    end: float = 12.0,
    battery: Callable[[float], float] = lambda t: 16.0,
) -> list[TrueState]:
    """Sample a path given in metres from the origin at the equator."""
    out = []
    for i in range(round(end / STEP) + 1):
        t = i * STEP
        east, north, alt = path(t)
        out.append(
            TrueState(
                T0 + t,
                north / M_PER_DEG,
                east / M_PER_DEG,
                alt,
                0.0,
                0.0,
                0.0,
                0.0,
                {"battery": battery(t)},
            )
        )
    return out


def run(objective: dict[str, Any], truth: dict[str, list[TrueState]]) -> Truth:
    """Judge one objective for vehicles a and b in a mission of 10 s."""
    mission = parse_mission(
        {
            "schema": 1,
            "mission": {
                "id": "judge",
                "duration_s": 10,
                "origin_deg": [0, 0],
                "telemetry_period_s": 0.12,
            },
            "vehicle_classes": {
                "quad": {
                    "domain": "aerial",
                    "position_error_m": 1.0,
                    "speed_mps": 12.0,
                    "drift_mps": 1.0,
                    "altitude_error_m": 1.0,
                    "vertical_rate_mps": 2.0,
                    "signals": {"battery": {"error": 0.1, "rate_per_s": 0.1}},
                }
            },
            "vehicles": [{"id": v, "class": "quad"} for v in truth],
            "groups": {"pair": {"vehicles": list(truth), "leader": "a"}}
            if len(truth) > 1
            else {},
            "regions": {"area": SQUARE, "base": BASE, "goal": GOAL},
            "levels": [{"name": "only", "ranking": ["it"]}],
            "objectives": {"it": objective},
        }
    )
    return judge(mission, truth, T0)["it"]


def spans(truth: Truth) -> list[tuple[float, float]]:
    return [(v.start_s, v.end_s) for v in truth.violations]


def near(pairs: list[tuple[float, float]]) -> list[Any]:
    return [pytest.approx(p, abs=1e-6) for p in pairs]


def eastward(t: float) -> tuple[float, float, float]:
    return (10.0 * t, 0.0, 20.0)


def still(t: float) -> tuple[float, float, float]:
    return (0.0, 0.0, 20.0)


# ------------------------------------------------- the types of objective
def test_stay_inside() -> None:
    leave = {"type": "stay_inside", "scope": "mission", "region": "base"}
    got = run(leave, {"a": states(eastward)})
    assert got.met is False
    assert spans(got) == near([(1.0, 10.0)])
    assert got.violations[0].known_s == pytest.approx(1.0)
    assert got.violations[0].vehicles == ("a",)
    area = {**leave, "region": "area"}
    assert run(area, {"a": states(eastward)}).met is True


def test_a_short_departure_is_allowed_by_the_tolerance() -> None:
    def out_and_back(t: float) -> tuple[float, float, float]:
        return (min(10 * t, max(0.0, 60 - 10 * t)), 0.0, 20.0)

    # outside the base from 1 to 5 s
    route = {"type": "stay_inside", "scope": "mission", "region": "base"}
    truth = {"a": states(out_and_back)}
    assert spans(run(route, truth)) == near([(1.0, 5.0)])
    assert run({**route, "tolerance_s": 4.5}, truth).met is True
    got = run({**route, "tolerance_s": 3.0}, truth)
    # an instant fails when the vehicle is not back 3 s after it
    assert spans(got) == near([(1.0, 2.0)])
    assert got.violations[0].known_s == pytest.approx(4.0)


def test_keep_apart_counts_the_altitude() -> None:
    apart = {"type": "keep_apart", "scope": "mission", "distance_m": 5}
    truth = {
        "a": states(eastward),
        "b": states(lambda t: (30.0, 3.0, 20.0)),
    }
    # 4 m along the track on each side of the closest point, at 3 s
    got = run(apart, truth)
    assert spans(got) == near([(2.6, 3.4)])
    assert got.violations[0].vehicles == ("a", "b")
    truth["b"] = states(lambda t: (30.0, 3.0, 24.5))
    assert run(apart, truth).met is True


def test_stay_close_and_formation() -> None:
    truth = {"a": states(still), "b": states(eastward)}
    close = {"type": "stay_close", "scope": "mission", "distance_m": 40}
    assert spans(run(close, truth)) == near([(4.0, 10.0)])
    band = {
        "type": "formation",
        "scope": "group",
        "group": "pair",
        "min_distance_m": 20,
        "max_distance_m": 40,
    }
    assert spans(run(band, truth)) == near([(0.0, 2.0), (4.0, 10.0)])
    planned = {**band, "maneuvers_s": [[0, 2.5], [6, 10]]}
    assert spans(run(planned, truth)) == near([(4.0, 6.0)])


def test_keep_between() -> None:
    limits = {
        "type": "keep_between",
        "scope": "mission",
        "quantity": "altitude",
        "min": 10,
        "max": 30,
    }
    climb = {"a": states(lambda t: (0.0, 0.0, 5.0 * t))}
    assert spans(run(limits, climb)) == near([(0.0, 2.0), (6.0, 10.0)])


def test_reach_in_time_late_and_early() -> None:
    reach = {"type": "reach", "scope": "mission", "region": "goal"}
    truth = {"a": states(eastward)}  # in the goal from 5 to 7 s
    got = run({**reach, "deadline_s": 8}, truth)
    assert (got.met, got.held_s) == (True, pytest.approx(2.0))
    late = run({**reach, "deadline_s": 4}, truth)
    assert spans(late) == near([(0.0, 4.0)])
    assert late.violations[0].known_s == 4.0
    early = run({**reach, "not_before_s": 6}, truth)
    assert spans(early) == near([(5.0, 6.0)])


@pytest.mark.parametrize(
    ("low_at", "goes", "met"),
    [
        (2.0, eastward, False),  # not halfway: it had to return
        (6.0, eastward, True),  # past the goal: it may go on
        (2.0, still, True),
    ],
)
def test_low_battery_with_a_rule(low_at: float, goes: Path, met: bool) -> None:
    objective = {
        "type": "respond",
        "scope": "mission",
        "quantity": "battery",
        "below": 14.0,
        "region": "base",
        "within_s": 1.0,
        "rules": [{"after": "goal", "region": "area", "within_s": 1.0}],
    }

    def battery(t: float) -> float:
        return 16.0 - 2.0 * t / low_at

    truth = {"a": states(goes, battery=battery)}
    got = run(objective, truth)
    assert got.met is met
    if not met:
        assert got.violations[0].start_s == pytest.approx(low_at)
        assert got.violations[0].known_s == pytest.approx(low_at + 1.0)


# --------------------------------------------- between two true states
def test_a_corner_cut_between_two_samples_is_seen() -> None:
    """Both samples are inside, and the line between them is not."""
    notch = Region(
        "area",
        ((0, 0), (1, 0), (1, 2), (0.6, 2), (0.5, 0.9), (0.4, 2), (0, 2)),
    )
    track = Track("a", (0.0, 0.02), ((0.38, 1.0, 0.0), (0.62, 1.0, 0.0)), {})
    assert all(notch.margin(p[:2]) > 0 for p in track.points)
    window = TimeWindow(((0.0, 0.02),))
    got = judge_formula(
        "it", Always(window, Inside("a", notch)), Motion([track])
    )
    (violation,) = got.violations
    width = 0.2 * 0.1 / 1.1  # of the notch at this height
    assert violation.duration_s == pytest.approx(0.02 * width / 0.24)
    assert violation.shorter_than_frame()


def test_a_close_pass_between_two_samples_is_seen() -> None:
    a = Track("a", (0.0, 0.02), ((-0.24, 0.0, 0.0), (0.24, 0.0, 0.0)), {})
    b = Track("b", (0.0, 0.02), ((0.0, 1.0, 0.0), (0.0, 1.0, 0.0)), {})
    window = TimeWindow(((0.0, 0.02),))
    got = judge_formula(
        "it", Always(window, Apart("a", "b", 1.01)), Motion([a, b])
    )
    half = math.sqrt(1.01**2 - 1)
    assert got.violations[0].duration_s == pytest.approx(0.02 * half / 0.24)


def test_touching_the_border_is_inside() -> None:
    region = Region("area", ((0, 0), (10, 0), (5, 5)))
    track = Track("a", (0.0, 0.1), ((0.0, 5.0, 0.0), (10.0, 5.0, 0.0)), {})
    when = Motion([track]).when(Inside("a", region))
    assert when.contains(0.05)
    assert when.spans[0][0][0] == when.spans[-1][1][0]


def test_a_corridor_with_a_corner() -> None:
    route = Corridor("route", ((0, 0), (10, 0), (10, 10)), 2.0)
    diagonal = Track("a", (0.0, 1.0), ((5.0, 0.0, 0.0), (10.0, 5.0, 0.0)), {})
    when = Motion([diagonal]).when(Not(Inside("a", route)))
    ((start, end),) = when.spans
    assert (start[0], end[0]) == pytest.approx((0.2, 0.8))
    assert (start[1], end[1]) == (1, 0)  # the border belongs to the route


# ------------------------------------------------- what is not settled
def test_a_record_that_ends_early_settles_only_what_happened() -> None:
    reach = {"type": "reach", "scope": "mission", "region": "goal"}
    short = {"a": states(eastward, end=4.0)}
    got = run(reach, short)
    assert got.met is None
    assert "ends at 4.00 s" in got.reason
    leave = {"type": "stay_inside", "scope": "mission", "region": "base"}
    assert run(leave, short).met is False
    assert run({**leave, "region": "area"}, short).met is None


def test_an_answer_still_possible_is_not_settled() -> None:
    track = Track("a", (0.0, 5.0), ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0)), {})
    far = Region("far", ((50, 0), (60, 0), (60, 9)))
    near_by = Region("near", ((-1, -1), (1, -1), (0, 5)))
    formula = Respond(
        TimeWindow(((4.0, 5.0),)), Inside("a", near_by), Inside("a", far), 2.0
    )
    assert judge_formula("it", formula, Motion([track])).met is None
    early = Respond(
        TimeWindow(((2.0, 5.0),)), Inside("a", near_by), Inside("a", far), 2.0
    )
    got = judge_formula("it", early, Motion([track]))
    assert spans(got) == near([(2.0, 3.0)])


def test_missing_states_are_told() -> None:
    leave = {"type": "stay_inside", "scope": "mission", "region": "area"}
    good = states(still)
    gap = {"a": good[:100] + good[120:]}
    assert "from 1.98 to 2.40 s" in run(leave, gap).reason
    assert "before 0.40 s" in run(leave, {"a": good[20:]}).reason
    assert "no true state of a" in run(leave, {"a": []}).reason
    assert run(leave, {"a": good[1:]}).met is True  # starts 20 ms later
    frame = LocalFrame(0.0, 0.0)
    with pytest.raises(MotionError, match="two true states"):
        Track.of("a", [good[0], good[0]], frame, T0)


def test_a_signal_without_a_true_value_is_told() -> None:
    limits = {
        "type": "keep_between",
        "scope": "mission",
        "quantity": "battery",
        "min": 10,
    }
    bare = [
        TrueState(s.t, s.lat, s.lon, s.alt, 0, 0, 0, 0) for s in states(still)
    ]
    got = run(limits, {"a": bare})
    assert got.met is None
    assert "battery" in got.reason
    with pytest.raises(MotionError, match="ghost"):
        Motion([]).when(Inside("ghost", Region("r", ((0, 0), (1, 0), (0, 1)))))


def test_a_step_along_the_border_of_a_corridor() -> None:
    """The border begins where the step only touches the round corner."""
    route = Corridor("route", ((0, 1), (8, 1), (8, 9)), 2.0)
    track = Track("a", (0.0, 1.0), ((11.594, 0.0, 0.0), (1.0, 0.0, 0.0)), {})
    when = Motion([track]).when(Inside("a", route))
    ((start, _),) = when.spans
    assert start[0] == pytest.approx((11.594 - 8.0) / 10.594, abs=1e-3)


# ---------------------------------------------------------------- depth
def depths(truth: Truth) -> list[Any]:
    return [v.depth for v in truth.violations]


def test_depth_of_a_condition_that_must_hold() -> None:
    leave = {"type": "stay_inside", "scope": "mission", "region": "base"}
    truth = {"a": states(eastward)}  # 90 m beyond the border at 10 s
    assert depths(run(leave, truth)) == [pytest.approx(90.0, abs=1e-6)]
    limits = {
        "type": "keep_between",
        "scope": "mission",
        "quantity": "altitude",
        "min": 10,
        "max": 30,
    }
    climb = {"a": states(lambda t: (0.0, 0.0, 5.0 * t))}
    assert depths(run(limits, climb)) == [
        pytest.approx(10.0, abs=1e-6),
        pytest.approx(20.0, abs=1e-6),
    ]


def test_depth_of_a_crossing_is_at_its_closest_point() -> None:
    apart = {"type": "keep_apart", "scope": "mission", "distance_m": 5}
    truth = {
        "a": states(eastward),
        "b": states(lambda t: (30.0, 3.0, 20.0)),
    }
    assert depths(run(apart, truth)) == [pytest.approx(2.0, abs=0.01)]


def test_depth_with_a_tolerance_is_what_was_missing_at_the_best_time() -> None:
    """The vehicle leaves at 1 s and never comes back, or comes back late."""
    route = {
        "type": "stay_inside",
        "scope": "mission",
        "region": "base",
        "tolerance_s": 1.5,
    }
    (depth,) = depths(run(route, {"a": states(eastward)}))
    # at the last instant, 10 s, it is 90 m away and still leaving
    assert depth == pytest.approx(90.0, abs=0.3)

    def out_and_back(t: float) -> tuple[float, float, float]:
        return (min(10 * t, max(0.0, 60 - 10 * t)), 0.0, 20.0)

    # out from 1 to 5 s; from 1 s on, 3 s later it is still 10 m away
    (depth,) = depths(
        run({**route, "tolerance_s": 3.0}, {"a": states(out_and_back)})
    )
    # the best start is where leaving and coming back are as far: 1.5 s
    assert depth == pytest.approx(5.0, abs=0.3)


def test_depth_of_a_place_never_reached() -> None:
    reach = {
        "type": "reach",
        "scope": "mission",
        "region": "goal",
        "deadline_s": 4,
    }
    truth = {"a": states(eastward)}  # 10 m short of it at the deadline
    assert depths(run(reach, truth)) == [pytest.approx(10.0, abs=1e-6)]


def test_a_rule_on_the_past_has_no_depth() -> None:
    track = Track("a", (0.0, 1.0), ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0)), {})
    place = Region("far", ((50, 0), (60, 0), (60, 9)))
    past = ReachedBefore("a", place, AtLeast("a", "altitude", 5.0))
    window = TimeWindow(((0.0, 1.0),))
    motion = Motion([track])
    both = And((past, AtMost("a", "altitude", 1.0)))
    for condition in (
        past,
        Not(past),
        Or((both, past)),
        CountAtLeast(2, (past, past)),
    ):
        assert motion.margin(condition, 0.5) is None
    got = judge_formula("it", Always(window, past), motion)
    assert depths(got) == [None]
    got = judge_formula("it", Eventually(window, past), motion)
    assert depths(got) == [None]
