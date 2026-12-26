"""What really happened: the verdict that knows the truth (ADR 0009).

The judge applies the objectives of a mission to the true state of the
simulated vehicles. It is the reference for the verdicts of the twin,
which only sees the telemetry that arrives.

Every violation counts, however short (decision D157). Its duration is
kept, because the twin works in frames of 125 ms and calls an objective
violated only when it fails during a whole frame. A violation shorter
than a frame can never be confirmed by the twin, even with perfect
telemetry, so the experiments report it apart.

The depth of a violation is kept too (decision D160). The twin confirms
one only when it is deeper than the uncertainty of the telemetry, so
duration and depth together tell a violation that the twin could not
confirm from one that it missed because messages were lost.
"""

from __future__ import annotations

import math
from collections import deque
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass

from ..record.format import TrueState
from .motion import MAX_GAP_S, Motion, MotionError, Track
from .objectives import (
    AllOf,
    Always,
    And,
    Condition,
    Eventually,
    Respond,
    Timed,
    TimeWindow,
    vehicles_of,
)
from .spec import MissionSpec
from .timesets import TimeSet

FRAME_S = 0.125
FINE_S = 0.005
COARSE_S = 0.02
"""Steps between the instants at which the depth is measured."""


@dataclass(frozen=True)
class Violation:
    """One stretch of time during which the objective was broken.

    ``start_s`` and ``end_s`` limit the instants at which the rule fails.
    For a condition with a tolerance or an answer with a deadline, these
    are the instants whose answer did not come in time. For a place never
    reached, they are those of the whole window. ``known_s`` is when it
    became a fact: at once, at the deadline, or at the end of the window.
    Times count from the start of the mission.

    ``depth`` says how badly the rule was broken, in metres or in the unit
    of the signal. For a condition that must hold all the time, it is the
    largest distance from holding. For a place or an answer that did not
    come in time, it is how much was still missing at the best moment. For
    a tolerance or a deadline, it is the largest such value over the
    broken instants. It is measured at steps of 5 to 20 ms, so it may be
    short by the way made in half a step. None for a rule on the past.
    """

    vehicles: tuple[str, ...]
    start_s: float
    end_s: float
    known_s: float
    depth: float | None = None

    @property
    def duration_s(self) -> float:
        """How long the rule was broken without a pause."""
        return self.end_s - self.start_s

    def shorter_than_frame(self, frame_s: float = FRAME_S) -> bool:
        """Tell whether it can cover no whole frame of the twin."""
        return self.duration_s < frame_s


@dataclass(frozen=True)
class Truth:
    """What really happened with one objective.

    ``met`` is None when the record does not settle it, and ``reason``
    says why. ``held_s`` is given when a place had to be reached and was:
    the longest stay without a pause, the shortest one when there are
    several places or vehicles.
    """

    objective: str
    met: bool | None
    violations: tuple[Violation, ...] = ()
    held_s: float | None = None
    reason: str = ""


@dataclass(frozen=True)
class _Part:
    violations: tuple[Violation, ...]
    settled: bool
    held_s: float | None = None


def judge(
    mission: MissionSpec,
    truth: Mapping[str, Sequence[TrueState]],
    t0: float,
    max_gap_s: float = MAX_GAP_S,
) -> dict[str, Truth]:
    """Judge every objective of the mission, in the order of the file.

    ``truth`` holds the states of each vehicle in order of time and ``t0``
    the Unix time of the start. An objective that needs a state that is
    missing gets no answer, with the reason.
    """
    tracks: dict[str, Track] = {}
    problems: dict[str, str] = {}
    for vehicle in mission.vehicles:
        try:
            tracks[vehicle] = Track.of(
                vehicle, truth.get(vehicle, ()), mission.frame, t0, max_gap_s
            )
        except MotionError as exc:
            problems[vehicle] = str(exc)
    result = {}
    for name, objective in mission.objectives.items():
        needed = vehicles_of(objective.formula)
        reason = next((problems[v] for v in needed if v in problems), "")
        if not reason:
            motion = Motion(tracks[v] for v in needed)
            try:
                result[name] = judge_formula(name, objective.formula, motion)
                continue
            except MotionError as exc:
                reason = str(exc)
        result[name] = Truth(name, None, reason=reason)
    return result


def judge_formula(name: str, formula: Timed, motion: Motion) -> Truth:
    """Judge one timed formula on a known motion."""
    parts = [_judge(part, motion) for part in _split(formula)]
    violations = tuple(
        sorted(
            (v for part in parts for v in part.violations),
            key=lambda v: (v.known_s, v.start_s, v.vehicles),
        )
    )
    if violations:
        return Truth(name, False, violations)
    if not all(part.settled for part in parts):
        return Truth(
            name, None, reason=f"the record ends at {motion.end:.2f} s"
        )
    held = [part.held_s for part in parts if part.held_s is not None]
    return Truth(name, True, held_s=min(held, default=None))


def _split(formula: Timed) -> Iterator[Timed]:
    """Yield the independent parts, so each violation names its vehicles.

    A conjunction holds all the time exactly when each part does.
    """
    match formula:
        case AllOf(parts):
            for part in parts:
                yield from _split(part)
        case Always(window, And(parts)):
            for condition in parts:
                yield from _split(Always(window, condition))
        case _:
            yield formula


def _instants(window: TimeWindow) -> TimeSet:
    return TimeSet.closed(window.intervals)


def _judge(formula: Timed, motion: Motion) -> _Part:
    vehicles = vehicles_of(formula)
    match formula:
        case Always(window, condition):
            broken = motion.when(condition).missing_in(
                _instants(window) & motion.domain
            )
            return _Part(
                tuple(_violations(motion, condition, broken, 0.0, vehicles)),
                window.end <= motion.end,
            )
        case Respond(window, trigger, response, within_s):
            asked = motion.when(trigger) & _instants(window)
            late = motion.when(response).before(within_s).missing_in(asked)
            decided = TimeSet.closed([(0.0, motion.end - within_s)])
            unknown = decided.missing_in(late)
            return _Part(
                tuple(
                    _violations(
                        motion, response, late & decided, within_s, vehicles
                    )
                ),
                window.end <= motion.end and not unknown,
            )
        case Eventually(window, condition):
            return _reached(vehicles, window, condition, motion)
        case AllOf():
            raise AssertionError("already split")


def _reached(
    vehicles: tuple[str, ...],
    window: TimeWindow,
    condition: Condition,
    motion: Motion,
) -> _Part:
    there = motion.when(condition) & _instants(window)
    if there:
        stay = max(end[0] - start[0] for start, end in there.spans)
        return _Part((), True, stay)
    if window.end > motion.end:
        return _Part((), False)
    missing = [
        _shortfalls(motion, condition, _steps(a, b))
        for a, b in window.intervals
    ]
    known = [min(m) for m in missing if m is not None]
    never = Violation(
        vehicles,
        window.start,
        window.end,
        window.end,
        min(known, default=None),
    )
    return _Part((never,), True)


def _violations(
    motion: Motion,
    condition: Condition,
    broken: TimeSet,
    within_s: float,
    vehicles: tuple[str, ...],
) -> Iterable[Violation]:
    for start, end in broken.spans:
        a, b = start[0], end[0]
        depth = _depth(motion, condition, a, b, within_s)
        yield Violation(vehicles, a, b, a + within_s, depth)


def _steps(start: float, end: float) -> list[float]:
    """Instants from start to end, closer together in a short stretch."""
    length = end - start
    step = min(COARSE_S, max(FINE_S, length / 200))
    n = max(8, math.ceil(length / step))
    return [start + length * i / n for i in range(n)] + [end]


def _shortfalls(
    motion: Motion, condition: Condition, times: Sequence[float]
) -> list[float] | None:
    """How much the condition misses at each instant; None if unknown."""
    values = []
    for t in times:
        margin = motion.margin(condition, t)
        if margin is None:
            return None
        values.append(-margin)
    return values


def _depth(
    motion: Motion,
    condition: Condition,
    start: float,
    end: float,
    within_s: float,
) -> float | None:
    """Largest shortfall over the broken instants.

    With a time to answer, the shortfall of an instant is the smallest one
    until its deadline.
    """
    times = _steps(start, end + within_s)
    short = _shortfalls(motion, condition, times)
    if short is None:
        return None
    if within_s == 0:
        return max(0.0, *short)
    deepest = 0.0
    waiting: deque[int] = deque()  # positions of rising shortfalls
    ahead = 0
    for i, t in enumerate(times):
        if t > end:
            break
        while ahead < len(times) and times[ahead] <= t + within_s:
            while waiting and short[waiting[-1]] >= short[ahead]:
                waiting.pop()
            waiting.append(ahead)
            ahead += 1
        while waiting[0] < i:
            waiting.popleft()
        deepest = max(deepest, short[waiting[0]])
    return deepest
