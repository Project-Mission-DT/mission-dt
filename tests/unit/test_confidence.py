"""The confidence on small cases whose answer is known by hand."""

from __future__ import annotations

import itertools
import json
import math
from collections.abc import Sequence
from dataclasses import replace
from random import Random

import pytest

from mission_dt.mission.geometry import LocalFrame, Region
from mission_dt.mission.motion import Track
from mission_dt.mission.objectives import (
    ALTITUDE,
    AllOf,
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
    Timed,
    TimeWindow,
)
from mission_dt.mission.spec import (
    Group,
    Level,
    Limits,
    MissionSpec,
    Objective,
    Vehicle,
)
from mission_dt.monitor import UNKNOWN, Monitor, Report
from mission_dt.monitor.calibration import (
    Logistic,
    Reading,
    by_flight,
    deviations_from,
    fit,
    from_content,
    joined,
    share_met,
    to_content,
)
from mission_dt.monitor.confidence import (
    AGES,
    MAX_AGE_S,
    STEP_S,
    Chance,
    Confidence,
    Deviations,
    Measured,
    Model,
    Uniform,
    _at_least,
    mask_of,
)
from mission_dt.monitor.sets import known

LIMITS = Limits(1.0, 4.0, 0.0, altitude_error_m=1.0, vertical_rate_mps=1.0)
FIELD = Region("field", ((-50, -50), (50, -50), (50, 50), (-50, 50)))
IN_FIELD = Inside("a", FIELD)
WHOLE = TimeWindow(((0.0, 60.0),))


def mission_of(formula: Timed, limits: Limits = LIMITS) -> MissionSpec:
    return MissionSpec(
        id="test",
        description="",
        duration_s=60.0,
        frame=LocalFrame(0.0, 0.0),
        telemetry_period_s=1.0,
        vehicles={v: Vehicle(v, "any", "surface", limits) for v in "ab"},
        groups={"g": Group("g", ("a", "b"))},
        regions={},
        levels=(Level(1, "one", ("o",)),),
        objectives={
            "o": Objective("o", "any", "mission", "", formula, 1, 1, 1.0)
        },
        digest="",
    )


def rows_of(*rates: tuple[float, float]) -> Deviations:
    """One row for each pair of rates, ahead and to the right, in m/s."""
    rows = []
    for ahead, right in rates:
        path = [
            (ahead * k * STEP_S, right * k * STEP_S, 0.0) for k in range(AGES)
        ]
        rows.append({"any": [path, path]})
    names = tuple(f"f{i}" for i in range(len(rows)))
    return Deviations({"any": ()}, tuple(rows), names)


def at(tau: float, east: float, north: float = 0.0, up: float = 0.0) -> Report:
    return Report(tau, round(tau) + 1, east, north, up, (0.0, 1.0))


def judged(
    formula: Timed,
    model: Model | Deviations,
    reports: Sequence[tuple[str, Report]],
    now: float,
    **options: object,
) -> Confidence:
    mission = mission_of(formula)
    monitor = Monitor(mission)
    if isinstance(model, Deviations):
        model = Measured(mission, model)
    confidence = Confidence(monitor, model, **options)  # type: ignore[arg-type]
    waiting = sorted(reports, key=lambda item: item[1].tau)
    for edge in monitor.cells.edges[1 : monitor.cells.ended_by(now) + 1]:
        ready = [r for r in waiting if r[1].tau <= edge]
        waiting = waiting[len(ready) :]
        monitor.frame(edge, ready)
    return confidence


def number(share: int, total: int) -> float:
    return (share + 0.5) / (total + 1)


# ------------------------------------------------------------- the masks
def test_masks_keep_the_order_of_the_samples() -> None:
    assert mask_of([True, False, True, True]) == 0b1101
    assert mask_of([]) == 0


def test_at_least_counts_the_masks() -> None:
    draw = Random(3)
    for _ in range(200):
        masks = [draw.getrandbits(12) for _ in range(draw.randint(1, 5))]
        for count in range(1, len(masks) + 1):
            expected = mask_of(
                [
                    sum(mask >> i & 1 for mask in masks) >= count
                    for i in range(12)
                ]
            )
            assert _at_least(count, masks) == expected


# ------------------------------------------------- measured deviations
def straight_track(name: str, east_mps: float, north_mps: float) -> Track:
    times = tuple(float(t) for t in range(61))
    return Track(
        name,
        times,
        tuple((east_mps * t, north_mps * t, 0.1 * t) for t in times),
        {},
    )


def test_deviations_are_ahead_and_to_the_right() -> None:
    """The vehicle reports 1 m/s to the east and drifts 0.5 m/s south."""
    mission = mission_of(Always(WHOLE, IN_FIELD))
    tracks = {v: straight_track(v, 1.2, -0.5) for v in "ab"}
    reports = {v: [Report(5.0, 1, 6.0, -2.5, 0.5, (1.0, 0.0))] for v in tracks}
    found = deviations_from(mission, tracks, reports, [7.0], "f")
    first, second = found.rows[0]["any"]
    assert len(first) == AGES
    assert first == second
    assert first[0] == pytest.approx((0.0, 0.0, 0.0))
    ahead, right, up = first[8]  # 2 s later
    assert (ahead, right, up) == pytest.approx((0.4, 1.0, 0.2))


def test_deviations_need_a_report() -> None:
    mission = mission_of(Always(WHOLE, IN_FIELD))
    tracks = {v: straight_track(v, 1.0, 0.0) for v in "ab"}
    reports = {v: [at(5.0, 5.0)] for v in tracks}
    with pytest.raises(ValueError, match="sent nothing by"):
        deviations_from(mission, tracks, reports, [4.0], "f")


def test_the_flight_that_is_judged_is_left_out() -> None:
    both = joined([rows_of((1.0, 0.0), (2.0, 0.0)), rows_of((3.0, 0.0))])
    assert both.flights == ("f0", "f1", "f0")
    left = both.without("f0")
    assert left.flights == ("f1",)
    assert left.rows[0]["any"][0][4] == (2.0, 0.0, 0.0)


def test_deviations_survive_a_file() -> None:
    before = rows_of((1.0, -0.5), (0.0, 0.25))
    content = json.loads(json.dumps(to_content(before)))
    after = from_content(content)
    assert after.flights == before.flights
    assert after.rows[0]["any"][1][10] == before.rows[0]["any"][1][10]
    content["ages"] = 3
    with pytest.raises(ValueError, match="another format"):
        from_content(content)


# ------------------------------------------------------------ one place
def test_the_share_of_the_samples_that_stay_inside() -> None:
    """At 48 m, 4 s later, samples of 1 m/s to the right are outside."""
    deviations = rows_of(*[(0.0, 1.0)] * 3, *[(0.0, 0.0)] * 6)
    c = judged(Always(WHOLE, IN_FIELD), deviations, [("a", at(2, 48))], 6.0)
    assert c.monitor.now("o") == UNKNOWN
    share = number(6, 9)
    assert c.subjects_now("o") == {("a",): pytest.approx(share)}
    assert c.now("o") == Chance(pytest.approx(share), pytest.approx(share))


def test_a_definite_verdict_gets_no_number() -> None:
    deviations = rows_of((0.0, 1.0))
    c = judged(Always(WHOLE, IN_FIELD), deviations, [("a", at(2, 0))], 3.0)
    assert c.monitor.now("o") == 1
    assert c.now("o") is None
    assert c.subjects_now("o") == {}


def test_nothing_is_said_before_the_first_frame() -> None:
    mission = mission_of(Always(WHOLE, IN_FIELD))
    model = Measured(mission, rows_of((0.0, 0.0)))
    assert Confidence(Monitor(mission), model).now("o") is None


def test_samples_outside_the_limits_are_left_out() -> None:
    """No vehicle goes at 9 m/s when the limit is 4 m/s."""
    fast, slow = [(0.0, 9.0)] * 5, [(0.0, 0.0)] * 4
    one = [("a", at(2, 48))]
    c = judged(Always(WHOLE, IN_FIELD), rows_of(*fast, *slow), one, 6.0)
    assert c.subjects_now("o") == {("a",): pytest.approx(number(4, 4))}
    c = judged(Always(WHOLE, IN_FIELD), rows_of(*fast), one, 6.0)
    assert c.subjects_now("o") == {("a",): None}
    assert c.now("o") is None


def test_no_number_after_a_longer_silence_than_the_calibration() -> None:
    deviations = rows_of((0.0, 0.0))
    one = [("a", at(2, 48))]
    formula = Always(WHOLE, IN_FIELD)
    assert judged(formula, deviations, one, 2 + MAX_AGE_S).now("o")
    assert judged(formula, deviations, one, 3 + MAX_AGE_S).now("o") is None


def test_no_number_while_an_alarm_stands() -> None:
    jump = [("a", at(2, 0)), ("a", at(3, 48))]
    c = judged(Always(WHOLE, IN_FIELD), rows_of((0.0, 0.0)), jump, 5.0)
    assert c.monitor.alarmed == {"a"}
    assert c.subjects_now("o") == {("a",): None}


def test_no_number_without_a_report() -> None:
    c = judged(Always(WHOLE, IN_FIELD), rows_of((0.0, 0.0)), [], 5.0)
    assert c.subjects_now("o") == {("a",): None}


def test_samples_are_placed_along_the_direction_of_travel() -> None:
    """Going northeast, 2 m ahead and 1 m to the right."""
    mission = mission_of(Always(WHOLE, IN_FIELD))
    model = Measured(mission, rows_of((1.0, 0.5)))
    diagonal = math.sqrt(0.5)
    seen = Report(0.0, 1, 10.0, 20.0, 5.0, (3.0, 3.0))
    found = known((seen,), LIMITS, 2.0, 2.0)
    cloud = model.cloud("a", (seen,), found, 2.0)
    assert cloud is not None
    assert cloud.east == pytest.approx([16.0 + 3 * diagonal])
    assert cloud.north == pytest.approx([26.0 + 1 * diagonal])
    assert cloud.others[ALTITUDE] == pytest.approx([5.0])


def test_the_number_follows_the_time() -> None:
    """The two samples cross the border one after the other."""
    mission = mission_of(Always(WHOLE, IN_FIELD))
    monitor = Monitor(mission)
    model = Measured(mission, rows_of((0.0, 1.0), (0.0, 0.5)))
    confidence = Confidence(monitor, model)
    monitor.frame(0.125, [("a", at(0.0, 47.0))])
    seen = []
    for now in (2.0, 4.0, 7.0):
        monitor.frame(now)
        seen += confidence.subjects_now("o").values()
    assert seen == pytest.approx([number(k, 2) for k in (2, 1, 0)])


def test_samples_end_at_the_next_report() -> None:
    """Every sample was too far to the right until the vehicle was seen."""
    deviations = rows_of((0.0, 2.0), (0.0, 1.0))
    reports = [("a", at(0, 48)), ("a", at(10, 48))]
    c = judged(Always(WHOLE, IN_FIELD), deviations, reports, 10.0)
    model = c.model
    fleet = c.monitor.fleet
    pair = fleet.histories["a"].select(5.0, 5.0)
    found = fleet.over("a", 5.0, 5.0)
    assert found is not None
    cloud = model.cloud("a", pair, found, 5.0)
    assert cloud is not None
    assert cloud.east == pytest.approx([48.0, 48.0])
    assert c.subjects_so_far("o") == {("a",): pytest.approx(number(2, 2))}


def test_a_new_report_changes_what_is_said_of_the_past() -> None:
    """Both samples were out, until the vehicle was seen inside."""
    mission = mission_of(Always(WHOLE, IN_FIELD))
    monitor = Monitor(mission)
    model = Measured(mission, rows_of((0.0, 1.0), (0.0, 0.9)))
    confidence = Confidence(monitor, model)
    monitor.frame(0.125, [("a", at(0.0, 48.0))])
    monitor.frame(6.0)
    before = confidence.subjects_so_far("o")
    monitor.frame(6.0, [("a", at(6.0, 48.0))])
    after = confidence.subjects_so_far("o")
    assert before == {("a",): pytest.approx(number(0, 2))}
    assert after == {("a",): pytest.approx(number(2, 2))}


def test_altitude_and_position_are_one_subject() -> None:
    """Half the samples leave the field and the other half sink."""
    path_right = [(0.0, k * STEP_S, 0.0) for k in range(AGES)]
    path_down = [(0.0, 0.0, -0.5 * k * STEP_S) for k in range(AGES)]
    deviations = Deviations(
        {"any": ()},
        ({"any": [path_right] * 2}, {"any": [path_down] * 2}),
        ("f0", "f1"),
    )
    both = AllOf(
        (
            Always(WHOLE, IN_FIELD),
            Always(WHOLE, AtLeast("a", ALTITUDE, 9.0)),
        )
    )
    reports = [("a", at(2, 48, up=10.0))]
    c = judged(both, deviations, reports, 6.0)
    assert c.subjects_now("o") == {("a",): pytest.approx(number(0, 2))}


# ------------------------------------------------------ several vehicles
def test_several_vehicles_give_a_range() -> None:
    both = Always(WHOLE, And((IN_FIELD, Inside("b", FIELD))))
    deviations = rows_of(*[(0.0, 1.0)] * 2, *[(0.0, 0.0)] * 7)
    reports = [("a", at(2, 48)), ("b", at(2, 48))]
    c = judged(both, deviations, reports, 6.0)
    one = number(7, 9)
    found = c.now("o")
    assert found == Chance(pytest.approx(2 * one - 1), pytest.approx(one))
    halved = {"any": lambda share: share / 2}
    found = judged(both, deviations, reports, 6.0, corrections=halved).now("o")
    assert found == Chance(0.0, pytest.approx(one / 2))


def test_a_vehicle_that_is_sure_counts_as_met() -> None:
    both = Always(WHOLE, And((IN_FIELD, Inside("b", FIELD))))
    deviations = rows_of((0.0, 1.0), (0.0, 0.0))
    reports = [("a", at(2, 48)), ("b", at(2, 0))]
    found = judged(both, deviations, reports, 6.0).now("o")
    share = pytest.approx(number(1, 2))
    assert found == Chance(share, share)


def test_a_pair_is_judged_with_the_same_row() -> None:
    """Both drift with the same wind, so their distance does not change."""
    deviations = rows_of(*[(0.0, s) for s in (-3.0, -1.0, 0.0, 1.0, 3.0)])
    apart = Always(WHOLE, Apart("a", "b", 10.0))
    reports = [("a", at(2, 0)), ("b", at(2, 12))]
    c = judged(apart, deviations, reports, 6.0)
    assert c.subjects_now("o") == {("a", "b"): pytest.approx(number(5, 5))}


def test_vehicles_of_one_row_take_different_paths() -> None:
    still = [(0.0, 0.0, 0.0)] * AGES
    moving = [(0.0, 1.0 * k * STEP_S, 0.0) for k in range(AGES)]
    deviations = Deviations(
        {"any": ()}, ({"any": [still, moving]},) * 2, ("f0", "f1")
    )
    mission = mission_of(Always(WHOLE, IN_FIELD))
    model = Measured(mission, deviations)
    assert model._column("a", 4)[1] == (0.0, 1.0)
    assert model._column("b", 4)[1] == (1.0, 0.0)


def test_groups_do_not_share_the_row() -> None:
    mission = mission_of(Always(WHOLE, IN_FIELD))
    mission = replace(
        mission, groups={"g": Group("g", ("a",)), "h": Group("h", ("b",))}
    )
    model = Measured(mission, rows_of((0, 0), (0, 1), (0, 2), (0, 3)))
    assert model._column("a", 4)[1] == (0.0, 1.0, 2.0, 3.0)
    assert model._column("b", 4)[1] == (2.0, 3.0, 0.0, 1.0)


# --------------------------------------------------- formulas over time
def test_a_deadline_looks_at_the_whole_window() -> None:
    """One sample of four crosses the place during the silence."""
    place = Region("place", ((8, -3), (12, -3), (12, 3), (8, 3)))
    reach = Eventually(TimeWindow(((0.0, 10.0),)), Inside("a", place))
    deviations = rows_of((0, 1), (0, 0), (0, -1), (0, -2))
    c = judged(reach, deviations, [("a", at(0.1, 2))], 10.5)
    assert c.monitor.now("o") == UNKNOWN
    # north at 1 m/s: it is beyond the place when it gets that far
    assert c.subjects_now("o") == {("a",): pytest.approx(number(0, 4))}
    wide = Region("place", ((8, -30), (12, -30), (12, 30), (8, 30)))
    reach = Eventually(TimeWindow(((0.0, 10.0),)), Inside("a", wide))
    c = judged(reach, deviations, [("a", at(0.1, 2))], 10.5)
    assert c.subjects_now("o") == {("a",): pytest.approx(number(1, 4))}


def test_an_answer_in_time_counts() -> None:
    """Out by 1 m at the last report; two of three samples come back."""
    back = Respond(WHOLE, Not(IN_FIELD), IN_FIELD, 6.0)
    deviations = rows_of((0, -1), (0, -0.5), (0, 0))
    reports = [("a", at(1, 40)), ("a", at(4, 51))]
    c = judged(back, deviations, reports, 11.0)
    assert c.monitor.now("o") == UNKNOWN
    assert c.subjects_now("o") == {("a",): pytest.approx(number(2, 3))}


def test_what_was_reached_before_an_event() -> None:
    """The first sample crosses the place at 4 s, the second at 8 s.

    The vehicle sinks below 5 m at about 6 s, and only a place reached
    before that counts.
    """
    place = Region("place", ((5, -90), (6, -90), (6, 90), (5, 90)))
    sinks = AtMost("a", ALTITUDE, 5.0)
    formula = Always(
        TimeWindow(((10.0, 60.0),)), ReachedBefore("a", place, sinks)
    )
    right = (1.0, 0.5)
    rows = tuple(
        {
            "any": [
                [
                    (0.0, side * k * STEP_S, -0.8 * k * STEP_S)
                    for k in range(AGES)
                ]
            ]
            * 2
        }
        for side in right
    )
    deviations = Deviations({"any": ()}, rows, ("f0", "f1"))
    c = judged(formula, deviations, [("a", at(0, 1.5, up=10.0))], 12.0)
    assert c.monitor.now("o") == UNKNOWN
    assert c.subjects_now("o") == {("a",): pytest.approx(number(1, 2))}


def test_conditions_are_combined_sample_by_sample() -> None:
    """Of three samples each condition holds in two, and both in one."""
    east = Region("east", ((0, -90), (90, -90), (90, 90), (0, 90)))
    west = Region("west", ((-90, -90), (1, -90), (1, 90), (-90, 90)))
    a, b = Inside("a", east), Inside("a", west)
    deviations = rows_of((0, 1), (0, 0), (0, -1))
    reports = [("a", at(1, 0.5))]
    for formula, expected in (
        (And((a, b)), 1),
        (Or((a, b)), 3),
        (CountAtLeast(2, (a, b)), 1),
        (Not(a), 1),
    ):
        c = judged(Always(WHOLE, formula), deviations, reports, 4.0)
        found = c.subjects_now("o")
        if isinstance(formula, And):  # judged as two parts of one vehicle
            assert len(c.monitor.parts["o"]) == 2
        assert found == {("a",): pytest.approx(number(expected, 3))}


# ------------------------------------------------------ the simple ways
def test_uniform_is_the_share_of_the_area() -> None:
    """A long border through the last place cuts the disc in half."""
    half = Region("half", ((-900, -900), (0, -900), (0, 900), (-900, 900)))
    mission = mission_of(Always(WHOLE, Inside("a", half)))
    c = judged(
        Always(WHOLE, Inside("a", half)),
        Uniform(mission, size=4000),
        [("a", at(2, 0))],
        5.0,
    )
    [share] = c.subjects_now("o").values()
    assert share == pytest.approx(0.5, abs=0.03)


# ------------------------------------------------------- the correction
def test_no_correction_changes_nothing() -> None:
    for said in (0.02, 0.3, 0.5, 0.97):
        assert Logistic()(said) == pytest.approx(said)


def test_the_correction_learns_that_the_numbers_were_too_sure() -> None:
    """The truth has half the log odds of what was said."""
    draw, readings = Random(7), []
    real = Logistic(0.5, 0.3)
    for flight in range(400):
        said = draw.choice((0.02, 0.1, 0.4, 0.7, 0.95, 0.99))
        met = draw.random() < real(said)
        readings.append(Reading(f"f{flight}", said, met))
    found = fit(readings)
    assert found.slope == pytest.approx(0.5, abs=0.12)
    assert found.offset == pytest.approx(0.3, abs=0.3)
    assert 0.05 < found(0.02) < 0.35


def test_few_flights_change_little() -> None:
    always = [Reading("f0", 0.9, True, 500.0)]
    assert fit(always)(0.9) == pytest.approx(0.9, abs=0.04)
    assert fit([]) == Logistic()


def test_every_flight_weighs_the_same() -> None:
    readings = [
        Reading("long", 0.5, False, 90.0),
        Reading("long", 0.6, True, 10.0),
        Reading("short", 0.5, True),
    ]
    assert [w for _, w in by_flight(readings)] == pytest.approx([0.9, 0.1, 1])
    assert share_met(readings) == pytest.approx(0.55)
    with pytest.raises(ValueError, match="no reading"):
        share_met([])


def test_the_fit_is_the_minimum_of_its_loss() -> None:
    draw = Random(5)
    readings = [
        Reading(f"f{i % 9}", draw.uniform(0.01, 0.99), draw.random() < 0.8)
        for i in range(60)
    ]
    best = fit(readings)

    def loss(c: Logistic) -> float:
        total = ((c.slope - 1) ** 2 + c.offset**2) / 2
        for r, w in by_flight(readings):
            p = c(r.said)
            total -= w * math.log(p if r.met else 1 - p)
        return total

    for a, b in itertools.product((-0.02, 0.0, 0.02), repeat=2):
        near = Logistic(best.slope + a, best.offset + b)
        assert loss(best) <= loss(near) + 1e-9
