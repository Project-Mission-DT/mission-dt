"""The exact judge against a second and slower way to the same answer."""

from __future__ import annotations

import bisect

from hypothesis import given
from hypothesis import strategies as st

from mission_dt.mission.geometry import Corridor, Region
from mission_dt.mission.judge import judge_formula
from mission_dt.mission.motion import Motion, Track
from mission_dt.mission.objectives import (
    Always,
    And,
    Apart,
    AtLeast,
    AtMost,
    Condition,
    CountAtLeast,
    Eventually,
    Inside,
    Near,
    Not,
    Or,
    ReachedBefore,
    Respond,
    TimeWindow,
    VehicleState,
    holds,
)
from mission_dt.mission.timesets import TimeSet

N = 6  # steps of 1 s
FINE = 60  # points per step of the slow way
CLOSE = 1e-3  # seconds from a change at which the two ways may differ

PLACES = (
    Region(
        "bent", ((0, 0), (10, 0), (10, 10), (6, 10), (5, 3), (4, 10), (0, 10))
    ),
    Region("triangle", ((3, -2), (12, 4), (2, 7))),
    Corridor("route", ((0, 1), (8, 1), (8, 9), (1, 4)), 2.0),
)

numbers = st.floats(-4, 14, allow_nan=False).map(lambda x: round(x, 3))


@st.composite
def tracks(draw: st.DrawFn, name: str) -> Track:
    inner = draw(st.lists(st.floats(0.05, N - 0.05), min_size=2, max_size=N))
    times = sorted({0.0, float(N), *(round(t, 2) for t in inner)})
    points = tuple(
        (draw(numbers), draw(numbers), draw(numbers)) for _ in times
    )
    charge = tuple(draw(numbers) for _ in times)
    return Track(name, tuple(times), points, {"battery": charge})


atoms = st.one_of(
    st.builds(Inside, st.sampled_from("ab"), st.sampled_from(PLACES)),
    st.builds(Apart, st.just("a"), st.just("b"), st.floats(1, 9)),
    st.builds(Near, st.just("a"), st.just("b"), st.floats(1, 9)),
    st.builds(
        AtLeast,
        st.sampled_from("ab"),
        st.sampled_from(["altitude", "battery"]),
        st.floats(0, 10),
    ),
    st.builds(
        AtMost, st.sampled_from("ab"), st.just("altitude"), st.floats(0, 10)
    ),
)
plain = st.recursive(
    atoms,
    lambda inner: st.one_of(
        st.builds(Not, inner),
        st.lists(inner, min_size=2, max_size=3).map(lambda p: And(tuple(p))),
        st.lists(inner, min_size=2, max_size=3).map(lambda p: Or(tuple(p))),
        st.lists(inner, min_size=3, max_size=3).map(
            lambda p: CountAtLeast(2, tuple(p))
        ),
    ),
    max_leaves=4,
)


def snapshot(motion: Motion, t: float) -> dict[str, VehicleState]:
    out = {}
    for name, track in motion.tracks.items():
        i = min(bisect.bisect_right(track.times, t), len(track.times) - 1)
        a, b = track.times[i - 1], track.times[i]
        u = (t - a) / (b - a)
        charge = track.signals["battery"]
        out[name] = VehicleState(
            *track.at(t),
            {"battery": charge[i - 1] + u * (charge[i] - charge[i - 1])},
        )
    return out


def clear_of(found: TimeSet, t: float) -> bool:
    return all(abs(t - key[0]) > CLOSE for span in found.spans for key in span)


INSTANTS = [N * (i + 0.5) / (N * FINE) for i in range(N * FINE)]


@given(a=tracks("a"), b=tracks("b"), condition=plain)
def test_a_condition_holds_exactly_when_the_judge_says(
    a: Track, b: Track, condition: Condition
) -> None:
    motion = Motion([a, b])
    found = motion.when(condition)
    for t in INSTANTS:
        if clear_of(found, t):
            assert found.contains(t) == holds(condition, snapshot(motion, t))


@given(
    a=tracks("a"),
    b=tracks("b"),
    place=st.sampled_from(PLACES),
    event=atoms,
)
def test_reached_before_an_event(
    a: Track, b: Track, place: Region | Corridor, event: Condition
) -> None:
    motion = Motion([a, b])
    arrival = motion.when(Inside("a", place))
    happened = motion.when(event)
    found = motion.when(ReachedBefore("a", place, event))  # type: ignore[arg-type]
    for t in INSTANTS[:: FINE // 6]:
        past = [s for s in INSTANTS if s <= t]
        slow = False
        for s in past:
            if arrival.contains(s):
                slow = True
                break
            if happened.contains(s):
                break
        keys = [k for k in (arrival.first, happened.first) if k is not None]
        firsts = [k[0] for k in keys]
        close = any(abs(t - f) < 2 / FINE for f in firsts) or (
            len(firsts) == 2 and abs(firsts[0] - firsts[1]) < 2 / FINE
        )
        brief = any(
            e[0] - s[0] < 2 / FINE
            for item in (arrival, happened)
            for s, e in item.spans
        )
        if not close and not brief:
            assert found.contains(t) == slow


@given(
    a=tracks("a"),
    b=tracks("b"),
    first=plain,
    second=plain,
    within=st.floats(0.2, 2.0),
)
def test_timed_formulas(
    a: Track, b: Track, first: Condition, second: Condition, within: float
) -> None:
    """Every violation is one, and nothing else is broken."""
    motion = Motion([a, b])
    window = TimeWindow(((0.5, 3.5),))
    now, then = motion.when(first), motion.when(second)
    inside = [t for t in INSTANTS if 0.5 < t < 3.5]

    def broken(formula: Always | Respond) -> TimeSet:
        got = judge_formula("it", formula, motion)
        assert got.met is (not got.violations)
        spans = [(v.start_s, v.end_s) for v in got.violations]
        assert all(v.known_s >= v.start_s for v in got.violations)
        return TimeSet.closed(spans)

    always = broken(Always(window, first))
    answer = broken(Respond(window, first, second, within))
    for t in inside:
        if clear_of(always, t) and clear_of(now, t):
            assert always.contains(t) == (not now.contains(t))
        if clear_of(answer, t) and clear_of(now, t):
            ahead = [s for s in INSTANTS if t <= s <= t + within]
            replied = any(then.contains(s) for s in ahead)
            if answer.contains(t):
                assert now.contains(t)
                assert not replied
            elif now.contains(t) and not replied:
                # the slow way may miss an answer between its points
                late = then.before(within)
                assert late.contains(t)
    reached = judge_formula("it", Eventually(window, first), motion)
    if any(now.contains(t) for t in inside):
        assert reached.met is True
    if reached.met:
        assert reached.held_s is not None


@given(a=tracks("a"), b=tracks("b"), condition=plain)
def test_the_margin_has_the_sign_of_the_condition(
    a: Track, b: Track, condition: Condition
) -> None:
    motion = Motion([a, b])
    found = motion.when(condition)
    for t in INSTANTS[::7]:
        margin = motion.margin(condition, t)
        assert margin is not None
        if clear_of(found, t) and abs(margin) > 1e-6:
            assert found.contains(t) == (margin > 0)
