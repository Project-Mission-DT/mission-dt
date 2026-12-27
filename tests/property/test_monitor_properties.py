"""The monitor against the truth, and against a slow way to its verdicts.

Vehicles move at random within their declared limits, their reports have
errors within the declared ones, and the link loses, delays and reorders
messages. Then no definite verdict may be wrong (theorem T1), none may be
withdrawn (corollary 1), and the monitor must know everything that the
definitions of the formal model give when they are computed from scratch.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from hypothesis import given, settings
from hypothesis import strategies as st

from mission_dt.mission.geometry import Corridor, LocalFrame, Region
from mission_dt.mission.judge import judge_formula
from mission_dt.mission.motion import Motion, Track
from mission_dt.mission.objectives import (
    ALTITUDE,
    AllOf,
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
from mission_dt.monitor import FAILS, HOLDS, UNKNOWN, Monitor, Report
from mission_dt.monitor.engine import split
from mission_dt.monitor.sets import History, clash, known
from mission_dt.monitor.state import atom_verdict, kleene

END = 8.0
FRAME = 0.25
STEP = 0.05
VEHICLES = ("a", "b")
PLACES = (
    Region("field", ((-6, -6), (6, -6), (6, 6), (1, 6), (0, 1), (-6, 6))),
    Region("base", ((3, 3), (9, 3), (9, 9), (3, 9))),
    Corridor("route", ((-8, 0), (0, 0), (8, 5)), 5.0),
)

places = st.sampled_from(PLACES)
vehicles = st.sampled_from(VEHICLES)
bounds = st.integers(-4, 8).map(float)
atoms = st.one_of(
    st.builds(Inside, vehicles, places),
    st.builds(Apart, st.just("a"), st.just("b"), st.floats(1, 8)),
    st.builds(Near, st.just("a"), st.just("b"), st.floats(1, 12)),
    st.builds(AtLeast, vehicles, st.sampled_from([ALTITUDE, "fuel"]), bounds),
    st.builds(AtMost, vehicles, st.sampled_from([ALTITUDE, "fuel"]), bounds),
)
leaves = st.one_of(
    atoms,
    atoms,
    st.builds(ReachedBefore, vehicles, places, atoms),
)


def _wider(
    parts: st.SearchStrategy[Condition],
) -> st.SearchStrategy[Condition]:
    several = st.lists(parts, min_size=2, max_size=3).map(tuple)
    return st.one_of(
        st.builds(Not, parts),
        st.builds(And, several),
        st.builds(Or, several),
        st.builds(CountAtLeast, st.integers(1, 2), several),
    )


conditions = st.recursive(leaves, _wider, max_leaves=4)


@st.composite
def windows(draw: st.DrawFn) -> TimeWindow:
    cuts = draw(
        st.lists(
            st.integers(0, 24).map(lambda k: k / 3),
            min_size=2,
            max_size=4,
            unique=True,
        )
    )
    cuts = sorted(cuts)
    return TimeWindow.of(zip(cuts[::2], cuts[1::2], strict=False))


simple = st.one_of(
    st.builds(Always, windows(), conditions),
    st.builds(Eventually, windows(), conditions),
    st.builds(
        Respond, windows(), conditions, conditions, st.sampled_from([0.5, 2.0])
    ),
)
formulas = st.one_of(
    simple, st.lists(simple, min_size=2, max_size=3).map(tuple).map(AllOf)
)


@dataclass(frozen=True)
class Flight:
    """True tracks, limits and the messages with their arrival times."""

    tracks: dict[str, Track]
    limits: dict[str, Limits]
    messages: list[tuple[float, str, Report]]


@st.composite
def flights(draw: st.DrawFn) -> Flight:
    rng = random.Random(draw(st.integers(0, 2**32)))
    loss = draw(st.sampled_from([0.0, 0.3, 0.8]))
    delay = draw(st.sampled_from([0.0, 1.5]))
    tracks, limits, messages = {}, {}, []
    for name in VEHICLES:
        limit = Limits(
            position_error_m=draw(st.sampled_from([0.05, 0.6])),
            speed_mps=draw(st.sampled_from([0.5, 3.0])),
            drift_mps=0.5,
            altitude_error_m=0.2,
            vertical_rate_mps=1.0,
            velocity_error_mps=draw(st.sampled_from([None, 0.1])),
            acceleration_mps2=2.0,
            clock_error_s=draw(st.sampled_from([0.0, 0.05])),
            signals={"fuel": SignalLimits(0.1, 0.5)},
        )
        limits[name] = limit
        track, speeds = _motion(rng, name, limit)
        tracks[name] = track
        for k in range(round(END / 0.2) + 1):
            true_tau = min(END, k * 0.2 + rng.uniform(0, 0.05))
            if rng.random() < loss or 3 < true_tau < 3 + 2 * loss:
                continue
            tau = true_tau + rng.uniform(-1, 1) * limit.clock_error_s
            report = _report(rng, track, speeds, limit, k, true_tau, tau)
            arrival = max(tau, true_tau) + rng.uniform(0, delay)
            messages.append((arrival, name, report))
    messages.sort(key=lambda m: m[0])
    return Flight(tracks, limits, messages)


def _motion(
    rng: random.Random, name: str, limit: Limits
) -> tuple[Track, list[tuple[float, float]]]:
    n = round(END / STEP)
    top = limit.horizontal_rate_mps
    x, y = rng.uniform(-7, 7), rng.uniform(-7, 7)
    h, fuel = rng.uniform(-2, 6), rng.uniform(0, 8)
    heading, speed = rng.uniform(0, 2 * math.pi), rng.uniform(0, top)
    vx, vy = speed * math.cos(heading), speed * math.sin(heading)
    climb, burn = 0.0, 0.0
    points, fuels, speeds = [(x, y, h)], [fuel], [(vx, vy)]
    pull = (0.0, 0.0)
    for i in range(n):
        if i % 10 == 0:
            turn = rng.uniform(0, 2 * math.pi)
            # Less than the declared 2 m/s2: the velocity of a report is
            # that of a step, and the true one jumps between steps.
            pull = (1.5 * math.cos(turn), 1.5 * math.sin(turn))
            climb, burn = rng.uniform(-1, 1), rng.uniform(-0.5, 0.5)
        wx, wy = vx + pull[0] * STEP, vy + pull[1] * STEP
        if math.hypot(wx, wy) <= top:
            vx, vy = wx, wy
        x, y, h = x + vx * STEP, y + vy * STEP, h + climb * STEP
        fuel += burn * STEP
        points.append((x, y, h))
        fuels.append(fuel)
        speeds.append((vx, vy))
    times = tuple(i * STEP for i in range(n + 1))
    track = Track(name, times, tuple(points), {"fuel": tuple(fuels)})
    return track, speeds


def _report(
    rng: random.Random,
    track: Track,
    speeds: list[tuple[float, float]],
    limit: Limits,
    seq: int,
    true_tau: float,
    tau: float,
) -> Report:
    x, y, h = track.at(true_tau)
    angle, size = rng.uniform(0, 2 * math.pi), rng.uniform(0, 0.99)
    velocity = None
    if limit.velocity_error_mps is not None:
        i = min(len(speeds) - 1, math.floor(true_tau / STEP) + 1)
        velocity = speeds[i]
    return Report(
        tau,
        seq + 1,
        x + size * limit.position_error_m * math.cos(angle),
        y + size * limit.position_error_m * math.sin(angle),
        h + rng.uniform(-0.99, 0.99) * limit.altitude_error_m,
        velocity,
        {"fuel": track.value("fuel", true_tau) + rng.uniform(-0.099, 0.099)},
    )


def mission_of(formula: Timed, limits: dict[str, Limits]) -> MissionSpec:
    objective = Objective("o", "any", "mission", "", formula, 1, 1, 1.0)
    return MissionSpec(
        id="test",
        description="",
        duration_s=END,
        frame=LocalFrame(0.0, 0.0),
        telemetry_period_s=0.2,
        vehicles={
            n: Vehicle(n, "any", "surface", x) for n, x in limits.items()
        },
        groups={},
        regions={},
        levels=(Level(1, "only", ("o",)),),
        objectives={"o": objective},
        digest="",
    )


def run(flight: Flight, formula: Timed) -> tuple[Monitor, list[list[int]]]:
    """Fly the messages; returns the verdicts of the parts, by frame."""
    monitor = Monitor(mission_of(formula, flight.limits), frame_s=FRAME)
    waiting, history = list(flight.messages), []
    for k in range(1, round((END + 2) / FRAME) + 1):
        now = k * FRAME
        ready = [(n, r) for t, n, r in waiting if t <= now]
        waiting = waiting[len(ready) :]
        monitor.frame(min(now, END), ready)
        history.append([part.verdict for part in monitor.parts["o"]])
    return monitor, history


@settings(max_examples=400, deadline=None)
@given(flights(), formulas)
def test_no_definite_verdict_is_wrong(flight: Flight, formula: Timed) -> None:
    monitor, history = run(flight, formula)
    assert not monitor.doubtful
    motion = Motion(flight.tracks.values())
    for i, part in enumerate(split(formula)):
        truth = judge_formula("o", part, motion)
        verdict = monitor.parts["o"][i].verdict
        if verdict != UNKNOWN and truth.met is not None:
            assert (verdict == HOLDS) == truth.met
        seen = [row[i] for row in history if row[i] != UNKNOWN]
        assert len(set(seen)) <= 1
        if seen:
            assert history[-1][i] == seen[0]
    for track in (*monitor.atoms.values(), *monitor.combined.values()):
        when = motion.when(track.condition)
        for j, verdict in enumerate(track.verdicts):
            start, end = monitor.cells.bounds(j)
            if verdict == UNKNOWN or end > END:
                continue
            for t in (start, (start + end) / 2, end):
                assert when.contains(t) == (verdict == HOLDS)


def slow_state(
    condition: Condition,
    final: dict[str, History],
    cells: list[tuple[float, float]],
    j: int,
) -> int:
    """Verdict of a cell straight from the definitions, all reports known."""

    def leaf(item: Condition, k: int) -> int:
        if isinstance(item, ReachedBefore):
            return before(item, k)
        sets = {}
        for name, history in final.items():
            reports = history.select(*cells[k])
            if reports:
                sets[name] = known(reports, history.limits, *cells[k])
        names = {
            v
            for v in (
                getattr(item, "vehicle", None),
                getattr(item, "first", None),
                getattr(item, "second", None),
            )
            if v is not None
        }
        return atom_verdict(item, sets) if names <= set(sets) else UNKNOWN

    def before(item: ReachedBefore, k: int) -> int:
        place = [
            leaf(Inside(item.vehicle, item.region), i) for i in range(k + 1)
        ]
        event = [leaf(item.event, i) for i in range(k + 1)]
        for e in range(k + 1):
            if place[e] == HOLDS and all(v == FAILS for v in event[:e]):
                return HOLDS
        if all(v == FAILS for v in place):
            return FAILS
        for g in range(k + 1):
            if event[g] == HOLDS and all(v == FAILS for v in place[: g + 1]):
                return FAILS
        return UNKNOWN

    return kleene(condition, lambda item: leaf(item, j))


def slow_verdict(
    formula: Timed,
    final: dict[str, History],
    cells: list[tuple[float, float]],
) -> int:
    """Verdict of a part over whole cells, by the definitions."""
    inside = [
        j
        for j, (start, end) in enumerate(cells)
        if formula.window.contains((start + end) / 2)
    ]
    last = [j for j, (_, end) in enumerate(cells) if end <= END + 1e-9]
    if isinstance(formula, Respond):
        ask = {j: slow_state(formula.trigger, final, cells, j) for j in inside}
        got = {j: slow_state(formula.response, final, cells, j) for j in last}
        answers = []
        for j in inside:
            start = cells[j][0]
            reach = [
                k
                for k in last
                if k >= j and cells[k][0] <= start + formula.within_s + 1e-9
            ]
            if ask[j] == FAILS or any(got[k] == HOLDS for k in reach):
                answers.append(HOLDS)
            elif (
                ask[j] == HOLDS
                and all(got[k] == FAILS for k in reach)
                and cells[reach[-1]][1] > start + formula.within_s
            ):
                answers.append(FAILS)
            else:
                answers.append(UNKNOWN)
        return min(answers)
    states = [slow_state(formula.condition, final, cells, j) for j in inside]
    return min(states) if isinstance(formula, Always) else max(states)


@settings(max_examples=250, deadline=None)
@given(flights(), formulas)
def test_monitor_knows_all_that_the_definitions_give(
    flight: Flight, formula: Timed
) -> None:
    monitor, _ = run(flight, formula)
    final = {n: History(limit) for n, limit in flight.limits.items()}
    for _, name, report in flight.messages:
        final[name].add(report)
    cells = [monitor.cells.bounds(j) for j in range(len(monitor.cells))]
    for part, found in zip(split(formula), monitor.parts["o"], strict=True):
        slow = slow_verdict(part, final, cells)
        if slow != UNKNOWN:
            assert found.verdict == slow


@settings(max_examples=300, deadline=None)
@given(
    st.integers(0, 2**32),
    st.sampled_from([0.6, 1.0, 1.4]),
    st.sampled_from([0.0, 4.0]),
)
def test_alarm_finds_every_pair_that_clashes(
    seed: int, haste: float, delay: float
) -> None:
    rng = random.Random(seed)
    limits = Limits(
        *(1.0, 2.0, 0.5),
        altitude_error_m=0.3,
        vertical_rate_mps=0.5,
        clock_error_s=rng.choice([0.0, 0.1]),
        signals={"fuel": SignalLimits(0.05, 0.05)},
    )
    history, seen, expected = History(limits, memory_s=4.0), [], -math.inf
    x = h = 0.0
    reports = []
    for k in range(50):
        x += haste * 2.5 * 0.2
        h += haste * 0.5 * 0.2 * rng.choice([1, 1, -1])
        fuel = 14 - haste * 0.05 * 0.2 * k + rng.uniform(-0.05, 0.05)
        reports.append(
            (
                k + delay * rng.random() * 5,
                Report(
                    *(k * 0.2, k + 1),
                    x + rng.uniform(-1, 1),
                    0.0,
                    h + rng.uniform(-0.3, 0.3),
                    None,
                    {"fuel": fuel},
                ),
            )
        )
    for _, new in sorted(reports, key=lambda r: r[0]):
        history.add(new)
        seen.append(new)
        oldest = max(r.tau for r in seen) - 4.0
        for old in seen[:-1]:
            if min(old.tau, new.tau) >= oldest and clash(old, new, limits):
                expected = max(expected, min(old.tau, new.tau) + 4.0)
        assert history.alarm_until == expected
        assert haste > 1.0 or expected == -math.inf
