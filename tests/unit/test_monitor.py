"""The monitor on small cases whose answer is known by hand."""

from __future__ import annotations

import itertools
import math
from dataclasses import replace

import pytest

from mission_dt.mission.geometry import LocalFrame, Region
from mission_dt.mission.objectives import (
    ALTITUDE,
    AllOf,
    Always,
    Apart,
    AtMost,
    Eventually,
    Inside,
    Not,
    Respond,
    Timed,
    TimeWindow,
)
from mission_dt.mission.spec import (
    Level,
    Limits,
    MissionSpec,
    Objective,
    SignalLimits,
    Vehicle,
)
from mission_dt.monitor import (
    FAILS,
    HOLDS,
    UNKNOWN,
    Answer,
    Monitor,
    Reason,
    Report,
    compare,
    status,
)
from mission_dt.monitor.cells import Cells
from mission_dt.monitor.methods import (
    COMPLETE_DATA,
    DEAD_RECKONING,
    LAST_REPORT,
    METHODS,
    TWIN,
    monitor_of,
    with_limits,
)
from mission_dt.monitor.replay import (
    PartTruth,
    Timeline,
    report_of,
    score,
    wrong_verdicts,
)
from mission_dt.monitor.sets import known, overlap_disc
from mission_dt.monitor.status import compare_level

LIMITS = Limits(1.0, 2.0, 0.0, altitude_error_m=0.5, vertical_rate_mps=1.0)
FIELD = Region("field", ((-50, -50), (50, -50), (50, 50), (-50, 50)))
IN_FIELD = Inside("a", FIELD)


def whole(end: float = 60.0) -> TimeWindow:
    return TimeWindow(((0.0, end),))


def mission_of(
    *formulas: Timed,
    limits: Limits = LIMITS,
    duration_s: float = 60.0,
    weights: tuple[float, ...] | None = None,
    levels: tuple[int, ...] | None = None,
    tied: tuple[bool, ...] | None = None,
) -> MissionSpec:
    n = len(formulas)
    level_of = levels or (1,) * n
    objectives = {}
    for i, formula in enumerate(formulas):
        objectives[f"o{i}"] = Objective(
            *(f"o{i}", "any", "mission", "", formula, level_of[i], i + 1),
            weights[i] if weights else 1 / level_of.count(level_of[i]),
            tied[i] if tied else False,
        )
    return MissionSpec(
        id="test",
        description="",
        duration_s=duration_s,
        frame=LocalFrame(0.0, 0.0),
        telemetry_period_s=1.0,
        vehicles={v: Vehicle(v, "any", "surface", limits) for v in ("a", "b")},
        groups={},
        regions={},
        levels=tuple(
            Level(
                number,
                f"level {number}",
                tuple(o.id for o in objectives.values() if o.level == number),
            )
            for number in sorted(set(level_of))
        ),
        objectives=objectives,
        digest="",
    )


def at(
    tau: float,
    east: float,
    north: float = 0.0,
    altitude: float = 0.0,
    velocity: tuple[float, float] | None = None,
) -> Report:
    return Report(tau, round(tau) + 1, east, north, altitude, velocity)


# --------------------------------------------------------- cells and sets
def test_cells_are_cut_where_windows_change() -> None:
    cells = Cells(1.0, [0.3, 0.5, 1.0, 7.0], frame_s=0.25)
    assert cells.edges == pytest.approx([0, 0.25, 0.3, 0.5, 0.75, 1.0])
    assert cells.of(TimeWindow(((0.3, 0.5), (0.75, 1.0)))) == [2, 4]
    assert cells.ended_by(0.29) == 1
    assert cells.ended_by(0.3) == 2
    assert list(cells.touching(0.3, 0.6)) == [2, 3]
    with pytest.raises(ValueError, match="above zero"):
        Cells(0.0, [])


def test_radius_grows_with_the_age_of_the_report() -> None:
    found = known((at(10.0, 5.0),), LIMITS, 12.0, 13.0)
    assert found.discs == ((1.0 + 2.0 * 3.0, 5.0, 0.0),)
    assert found.interval(ALTITUDE) == pytest.approx((-3.5, 3.5))


def test_velocity_gives_a_smaller_disc_at_first() -> None:
    limits = replace(LIMITS, velocity_error_mps=0.0, acceleration_mps2=0.5)
    found = known((at(0.0, 0.0, velocity=(2.0, 0.0)),), limits, 2.0, 2.0)
    assert found.discs[0] == pytest.approx((1.0 + 0.25 * 4, 4.0, 0.0))


def test_overlap_of_two_discs() -> None:
    lens = overlap_disc((5.0, 0.0, 0.0), (5.0, 8.0, 0.0))
    assert lens == pytest.approx((3.0, 4.0, 0.0))
    assert overlap_disc((5.0, 0.0, 0.0), (1.0, 1.0, 0.0)) is None
    assert overlap_disc((1.0, 0.0, 0.0), (1.0, 5.0, 0.0)) is None


# -------------------------------------------------------- always, reasons
def test_silence_turns_the_present_into_unknown_and_never_back() -> None:
    monitor = Monitor(mission_of(Always(whole(), IN_FIELD)))
    monitor.frame(1.0, [("a", at(1.0, 0.0))])
    assert monitor.now("o0") == HOLDS
    assert monitor.why("o0") is None
    monitor.frame(20.0)  # up to 39 m away: still inside
    assert monitor.now("o0") == HOLDS
    monitor.frame(30.0)  # up to 59 m away
    assert monitor.now("o0") == UNKNOWN
    assert monitor.why("o0") == Reason.OLD_DATA
    reading = monitor.so_far("o0")
    assert reading.verdict == UNKNOWN
    assert 24.0 < reading.confirmed_until < 26.0
    assert reading.unknown_s == pytest.approx(30 - reading.confirmed_until)
    # A report from the same place tells where it had been.
    monitor.frame(31.0, [("a", at(30.9, 0.0))])
    assert monitor.so_far("o0").verdict == HOLDS
    assert monitor.verdict("o0") == UNKNOWN  # the mission goes on
    for t in range(32, 61):
        monitor.frame(float(t), [("a", at(float(t), 0.0))])
    assert monitor.verdict("o0") == HOLDS


def test_near_the_border_not_even_a_fresh_report_helps() -> None:
    monitor = Monitor(mission_of(Always(whole(), IN_FIELD)))
    monitor.frame(0.0, [("a", at(0.0, 49.5))])
    monitor.frame(1.0)
    assert monitor.why("o0") == Reason.NEAR_LIMIT


def test_no_report_at_all() -> None:
    monitor = Monitor(mission_of(Always(whole(), IN_FIELD)))
    monitor.frame(1.0)
    assert monitor.now("o0") == UNKNOWN
    assert monitor.why("o0") == Reason.NO_DATA


def test_violation_is_final() -> None:
    monitor = Monitor(mission_of(Always(whole(), IN_FIELD)))
    monitor.frame(1.0, [("a", at(0.9, 55.0))])
    assert monitor.verdict("o0") == FAILS
    monitor.frame(9.0, [("a", at(8.9, 40.0))])
    assert monitor.now("o0") == HOLDS
    assert monitor.verdict("o0") == FAILS
    assert monitor.so_far("o0").verdict == FAILS


def test_short_violation_is_seen_at_the_instant_of_a_report() -> None:
    fast = replace(LIMITS, speed_mps=30.0, position_error_m=0.1)
    monitor = Monitor(mission_of(Always(whole(), IN_FIELD), limits=fast))
    monitor.frame(1.0, [("a", at(0.94, 50.5))])
    assert monitor.now("o0") == FAILS
    assert monitor.cells.bounds(7) == (0.875, 1.0)
    track = next(iter(monitor.atoms.values()))
    assert track.verdicts[7] == UNKNOWN  # not outside in the whole cell


# ------------------------------------------------- reach a place, respond
def test_deadline_is_lost_when_the_place_is_too_far() -> None:
    base = Region("base", ((40, -5), (50, -5), (50, 5), (40, 5)))
    monitor = Monitor(mission_of(Eventually(whole(30), Inside("a", base))))
    monitor.frame(1.0, [("a", at(1.0, -10.0))])
    assert monitor.now("o0") is None  # still time: nothing is asked
    monitor.frame(10.0, [("a", at(10.0, -9.0))])  # 40 m in 20 s: no
    assert monitor.verdict("o0") == FAILS
    assert monitor.now("o0") == FAILS


def test_place_reached_between_reports_is_not_claimed() -> None:
    base = Region("base", ((-3, -3), (3, -3), (3, 3), (-3, 3)))
    monitor = Monitor(mission_of(Eventually(whole(10), Inside("a", base))))
    monitor.frame(0.0, [("a", at(0.0, -8.0))])
    monitor.frame(9.0, [("a", at(8.0, 8.0))])  # it must have crossed
    assert monitor.verdict("o0") == UNKNOWN
    monitor.frame(9.5, [("a", at(4.0, 0.0))])  # late, and inside
    assert monitor.verdict("o0") == HOLDS


@pytest.mark.parametrize(
    ("back_at", "expected"), [(5.0, HOLDS), (30.0, FAILS)]
)
def test_tolerance_counts_the_time_outside(
    back_at: float, expected: int
) -> None:
    rule = Respond(whole(), Not(IN_FIELD), IN_FIELD, 10.0)
    limits = replace(LIMITS, speed_mps=30.0)
    monitor = Monitor(mission_of(rule, limits=limits))
    first_told = None
    for i in range(600):
        tau = i / 10
        # A jump is faster than the limits, so the alarm must stay out.
        monitor.fleet.histories["a"].alarm_until = -math.inf
        place = 60.0 if 2 <= tau < back_at else 40.0
        monitor.frame(tau, [("a", Report(tau, i, place, 0.0, 0.0))])
        if first_told is None and monitor.now("o0") == FAILS:
            first_told = tau
    if expected == FAILS:
        assert first_told is not None
        assert 12.0 <= first_told <= 12.6  # not when it left, at 2 s
        assert monitor.verdict("o0") == FAILS
    else:
        assert first_told is None
        assert monitor.verdict("o0") != FAILS


# ------------------------------------------------------------------ alarm
def test_alarm_opens_the_sets_and_marks_the_minute_before() -> None:
    monitor = Monitor(
        mission_of(
            Always(whole(), IN_FIELD), Always(whole(), Inside("b", FIELD))
        ),
        alarm_memory_s=10.0,
    )
    both = [("a", at(1.0, 0.0)), ("b", at(1.0, 0.0))]
    monitor.frame(1.0, both)
    assert monitor.guaranteed("o0")
    monitor.frame(2.0, [("a", at(2.0, 20.0)), ("b", at(2.0, 0.0))])
    assert monitor.alarmed == {"a"}
    assert monitor.now("o0") == UNKNOWN
    assert monitor.why("o0") == Reason.ALARM
    assert not monitor.guaranteed("o0")
    assert monitor.now("o1") == HOLDS
    assert monitor.guaranteed("o1")
    track = monitor.parts["o0"][0].track  # type: ignore[attr-defined]
    assert set(track.computed.values()) == {HOLDS}  # shown, not claimed
    monitor.frame(13.0, [("a", at(12.9, 20.0))])
    assert not monitor.alarmed
    assert monitor.now("o0") == HOLDS


def test_signals_are_watched_too() -> None:
    limits = replace(LIMITS, signals={"battery": SignalLimits(0.1, 0.01)})
    rule = Always(whole(), AtMost("a", "battery", 20.0))
    monitor = Monitor(mission_of(rule, limits=limits))
    for t, volts in ((1.0, 14.0), (2.0, 13.9), (3.0, 13.5)):
        report = Report(t, int(t), 0.0, 0.0, 0.0, None, {"battery": volts})
        monitor.frame(t, [("a", report)])
    assert monitor.alarmed == {"a"}


# ---------------------------------------------------------------- methods
def test_methods_differ_only_in_what_a_report_says_later() -> None:
    mission = mission_of(Always(whole(), IN_FIELD))
    now = {}
    for method in METHODS:
        monitor = monitor_of(method, mission)
        for t in range(4):
            place = at(float(t), 30.0 + 2 * t, velocity=(2.0, 0.0))
            monitor.frame(float(t), [("a", place)])
        for t in range(4, 13):
            monitor.frame(float(t))
        now[method] = monitor.now("o0")
    assert now == {
        TWIN: UNKNOWN,  # it may have left
        LAST_REPORT: HOLDS,
        DEAD_RECKONING: FAILS,  # 36 + 2 * 9 m
        COMPLETE_DATA: UNKNOWN,  # messages are missing
    }
    with pytest.raises(ValueError, match="unknown method"):
        monitor_of("guess", mission)


def test_complete_data_answers_when_nothing_is_missing() -> None:
    mission = mission_of(Always(whole(), IN_FIELD))
    monitor = monitor_of(COMPLETE_DATA, mission)
    monitor.frame(1.0, [("a", at(1.0, 0.0))])
    monitor.frame(4.0, [("a", at(4.0, 0.0))])  # numbers 2 and 5
    assert monitor.so_far("o0").verdict == UNKNOWN
    monitor.frame(5.0, [("a", at(2.0, 0.0)), ("a", at(3.0, 0.0))])
    assert monitor.so_far("o0").unknown_s <= 1.0


def test_limits_can_be_changed_for_a_condition() -> None:
    mission = mission_of(Always(whole(), IN_FIELD))
    wider = with_limits(
        mission, lambda v: replace(v.limits, position_error_m=9.0)
    )
    assert wider.vehicles["a"].limits.position_error_m == 9.0
    assert mission.vehicles["a"].limits.position_error_m == 1.0


# ----------------------------------------------------------------- replay
def test_velocity_of_a_message_is_turned_to_the_north() -> None:
    body = {
        "gps": [0.0, 0.001, 7.0],
        "vel": [3.0, 1.0, 0.0],
        "att": [0.0, 0.0, math.pi / 2],
        **{"t_meas": 12.0, "seq": 5, "vb": 14.5},
    }
    report = report_of(body, LocalFrame(0.0, 0.0), 10.0)
    assert report.tau == 2.0
    assert report.east == pytest.approx(111.32)
    assert report.velocity == pytest.approx((3.0, -1.0))
    assert report.signals == {"battery": 14.5}


def test_score_and_wrong_verdicts() -> None:
    monitor = Monitor(
        mission_of(Always(whole(4), IN_FIELD), duration_s=4.0), frame_s=1.0
    )
    line = bytes(v + 1 for v in (HOLDS, HOLDS, UNKNOWN, FAILS))
    timeline = Timeline((0.0, 1.0, 2.0, 3.0, 4.0), {"o0": (line,)}, monitor)
    truth = {"o0": (PartTruth(False, ((1.5, 3.5),)),)}
    found = score(timeline, truth)["o0"]
    assert (found.asked_s, found.unknown_s) == (4.0, 1.0)
    assert (found.violated_s, found.told_s) == (3.0, 1.0)
    assert (found.false_calm_s, found.false_alarm_s) == (1.0, 0.0)
    assert wrong_verdicts(timeline, truth) == ["o0[0]: 1 at 2.000 s"]
    calm = {"o0": (PartTruth(True, ()),)}
    assert wrong_verdicts(timeline, calm) == ["o0[0]: -1 at 4.000 s"]
    assert score(timeline, truth, 2.0, 4.0)["o0"].asked_s == 2.0


# ----------------------------------------------- priorities and versions
def test_score_of_a_level_is_a_range() -> None:
    rule = Always(whole(), IN_FIELD)
    mission = mission_of(*(rule,) * 3, weights=(0.5, 0.3, 0.2))
    (level,) = status(mission, {"o0": HOLDS, "o1": UNKNOWN, "o2": FAILS})
    assert level.verdict == FAILS
    assert (level.lowest, level.highest) == pytest.approx((0.5, 0.8))


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        ((1, 0, -1), (-1, 1, -1), Answer.FIRST),
        ((1, 0, 1), (1, 1, -1), Answer.MISSING_DATA),
        ((1, -1, -1), (-1, 1, 1), Answer.WEIGHTS),
        ((1, -1, 1), (1, -1, 1), Answer.EQUIVALENT),
        ((-1, 1, -1), (1, 0, -1), Answer.SECOND),
    ],
)
def test_examples_of_the_comparison(
    first: tuple[int, ...], second: tuple[int, ...], expected: Answer
) -> None:
    assert compare_level(first, second, (False,) * 3)[0] == expected


def corners(tied: tuple[bool, ...]) -> list[tuple[float, ...]]:
    """Extreme weight vectors that respect the ranking and the ties."""
    n = len(tied)
    return [
        tuple(1 / m if i < m else 0.0 for i in range(n))
        for m in range(1, n + 1)
        if not tied[m - 1]
    ]


@pytest.mark.parametrize(
    "tied", [(False, False, False), (True, False, False), (True, True, False)]
)
def test_comparison_agrees_with_every_case(tied: tuple[bool, ...]) -> None:
    """Try every completion with every extreme weight vector."""

    def values(verdict: int) -> tuple[int, ...]:
        return (0, 1) if verdict == UNKNOWN else (int(verdict == HOLDS),)

    for verdicts in itertools.product((-1, 0, 1), repeat=6):
        first, second = verdicts[:3], verdicts[3:]
        by_case = [
            [
                math.fsum(
                    w * (x - y) for w, x, y in zip(vector, a, b, strict=True)
                )
                for vector in corners(tied)
            ]
            for a in itertools.product(*map(values, first))
            for b in itertools.product(*map(values, second))
        ]
        gains = [g for case in by_case for g in case]
        never_behind = min(gains) > -1e-9
        never_ahead = max(gains) < 1e-9
        if never_behind and never_ahead:
            expected = Answer.EQUIVALENT
        elif never_behind:
            expected = Answer.FIRST
        elif never_ahead:
            expected = Answer.SECOND
        elif any(min(case) > -1e-9 or max(case) < 1e-9 for case in by_case):
            expected = Answer.MISSING_DATA
        else:
            expected = Answer.WEIGHTS
        answer, settled = compare_level(first, second, tied)
        assert answer == expected, verdicts
        ahead = min(gains) > 1e-9 or max(gains) < -1e-9
        assert settled == ahead


def test_levels_are_read_from_the_highest() -> None:
    rule = Always(whole(), IN_FIELD)
    mission = mission_of(*(rule,) * 2, levels=(1, 2))

    def answer(first: tuple[int, int], second: tuple[int, int]) -> Answer:
        return compare(
            mission,
            dict(zip(("o0", "o1"), first, strict=True)),
            dict(zip(("o0", "o1"), second, strict=True)),
        )

    assert answer((1, -1), (-1, 1)) == Answer.FIRST  # nothing makes up
    assert answer((1, 1), (1, -1)) == Answer.FIRST
    assert answer((1, 1), (1, 1)) == Answer.EQUIVALENT
    assert answer((1, -1), (0, 1)) == Answer.MISSING_DATA
    assert answer((1, 1), (0, 0)) == Answer.FIRST
    assert answer((0, 1), (0, 1)) == Answer.MISSING_DATA


def test_parts_of_an_objective_keep_their_own_time() -> None:
    base = Region("base", ((-3, -3), (3, -3), (3, 3), (-3, 3)))
    early = Always(whole(10), Not(Inside("a", base)))
    late = Eventually(TimeWindow(((10.0, 20.0),)), Inside("a", base))
    monitor = Monitor(mission_of(AllOf((early, late))))
    for t in range(21):
        place = 10.0 if t < 14 else 0.0
        monitor.fleet.histories["a"].limits = replace(LIMITS, speed_mps=20.0)
        monitor.frame(float(t), [("a", at(float(t), place))])
        monitor.fleet.histories["a"].alarm_until = -math.inf
    assert len(monitor.parts["o0"]) == 2
    assert monitor.parts["o0"][1].verdict == HOLDS


def test_two_vehicles() -> None:
    monitor = Monitor(mission_of(Always(whole(), Apart("a", "b", 10.0))))
    monitor.frame(1.0, [("a", at(1.0, 0.0)), ("b", at(1.0, 20.0))])
    assert monitor.now("o0") == HOLDS
    monitor.frame(4.0)
    assert monitor.now("o0") == UNKNOWN
    monitor.frame(9.0, [("a", at(8.9, 0.0)), ("b", at(8.9, 5.0))])
    assert monitor.now("o0") == FAILS
