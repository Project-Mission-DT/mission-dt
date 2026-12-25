"""Objectives of a mission: conditions at one instant, and time (ADR 0008).

A *condition* talks about one instant. The atomic ones have a margin:
the condition holds when the margin is zero or more, and the margin
changes by at most one metre (or one unit) when a vehicle involved moves
one metre (or its signal changes one unit). A *timed* formula adds
bounded time windows to conditions.

The monitor of package P5 evaluates these formulas over uncertainty
sets. This module evaluates conditions on known states only
(:func:`holds`), which is what the record of the true state needs. One
condition looks at the past, :class:`ReachedBefore`; :class:`ReachedLog`
follows it along a record.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, field

from .geometry import Place

ALTITUDE = "altitude"
"""Name of the altitude, in metres above the mission's reference."""


@dataclass(frozen=True)
class VehicleState:
    """True or assumed state of one vehicle at one instant."""

    east: float
    north: float
    altitude: float = 0.0
    signals: Mapping[str, float] = field(default_factory=dict)

    def quantity(self, name: str) -> float:
        """Altitude or a signal, by name."""
        return self.altitude if name == ALTITUDE else self.signals[name]


Snapshot = Mapping[str, VehicleState]


def _distance(states: Snapshot, a: str, b: str) -> float:
    p, q = states[a], states[b]
    return math.dist(
        (p.east, p.north, p.altitude), (q.east, q.north, q.altitude)
    )


@dataclass(frozen=True)
class Inside:
    """The vehicle is inside the region, border included."""

    vehicle: str
    region: Place

    def margin(self, states: Snapshot) -> float:
        """Signed distance to the border, positive inside."""
        s = states[self.vehicle]
        return self.region.margin((s.east, s.north))


@dataclass(frozen=True)
class Apart:
    """Two vehicles are at least ``distance_m`` apart, altitude included."""

    first: str
    second: str
    distance_m: float

    def margin(self, states: Snapshot) -> float:
        """Distance beyond the minimum."""
        return _distance(states, self.first, self.second) - self.distance_m


@dataclass(frozen=True)
class Near:
    """Two vehicles are at most ``distance_m`` apart, altitude included."""

    first: str
    second: str
    distance_m: float

    def margin(self, states: Snapshot) -> float:
        """Distance left before the maximum."""
        return self.distance_m - _distance(states, self.first, self.second)


@dataclass(frozen=True)
class AtLeast:
    """The altitude or a signal of the vehicle is ``bound`` or more."""

    vehicle: str
    quantity: str
    bound: float

    def margin(self, states: Snapshot) -> float:
        """Value above the bound."""
        return states[self.vehicle].quantity(self.quantity) - self.bound


@dataclass(frozen=True)
class AtMost:
    """The altitude or a signal of the vehicle is ``bound`` or less."""

    vehicle: str
    quantity: str
    bound: float

    def margin(self, states: Snapshot) -> float:
        """Value below the bound."""
        return self.bound - states[self.vehicle].quantity(self.quantity)


Atom = Inside | Apart | Near | AtLeast | AtMost


@dataclass(frozen=True)
class ReachedBefore:
    """The vehicle was in the region before an event, or at its start.

    Once the event has happened for the first time the answer is fixed,
    whatever the vehicle does next. Before the event, it tells whether
    the vehicle has been in the region so far. Times count from the start
    of the mission.
    """

    vehicle: str
    region: Place
    event: Atom


@dataclass(frozen=True)
class Not:
    """The condition does not hold."""

    part: Condition


@dataclass(frozen=True)
class And:
    """Every condition holds at the same instant."""

    parts: tuple[Condition, ...]


@dataclass(frozen=True)
class Or:
    """At least one condition holds."""

    parts: tuple[Condition, ...]


@dataclass(frozen=True)
class CountAtLeast:
    """At least ``count`` of the conditions hold at the same instant."""

    count: int
    parts: tuple[Condition, ...]


Condition = Atom | ReachedBefore | Not | And | Or | CountAtLeast


def holds(
    condition: Condition, states: Snapshot, log: ReachedLog | None = None
) -> bool:
    """Tell whether the condition holds for known states.

    ``log`` is needed only when the condition looks at the past, and must
    already include the states given.
    """
    match condition:
        case Not(part):
            return not holds(part, states, log)
        case And(parts):
            return all(holds(p, states, log) for p in parts)
        case Or(parts):
            return any(holds(p, states, log) for p in parts)
        case CountAtLeast(count, parts):
            return sum(holds(p, states, log) for p in parts) >= count
        case ReachedBefore():
            if log is None:
                raise ValueError("this condition needs the log of the past")
            return log.answer(condition)
        case _:
            return condition.margin(states) >= 0.0


class ReachedLog:
    """Follows every :class:`ReachedBefore` of some formulas in time."""

    def __init__(self, formulas: Iterable[Timed]) -> None:
        found = (p for f in formulas for p in _past(f))
        self._open = list(dict.fromkeys(found))
        self._answers = dict.fromkeys(self._open, False)

    def update(self, states: Snapshot) -> None:
        """Add the next states, in order of time."""
        still_open = []
        for item in self._open:
            if holds(Inside(item.vehicle, item.region), states):
                self._answers[item] = True
            elif not holds(item.event, states):
                still_open.append(item)
        self._open = still_open

    def answer(self, condition: ReachedBefore) -> bool:
        """Answer up to the last states added."""
        return self._answers[condition]


@dataclass(frozen=True)
class TimeWindow:
    """Union of closed intervals, in seconds from the mission start."""

    intervals: tuple[tuple[float, float], ...]

    @staticmethod
    def of(intervals: Iterable[tuple[float, float]]) -> TimeWindow:
        """Sort the intervals and join those that meet."""
        joined: list[tuple[float, float]] = []
        for start, end in sorted(intervals):
            if not (math.isfinite(start) and math.isfinite(end)):
                raise ValueError("window limits must be finite")
            if start > end:
                raise ValueError(f"window ends before it starts: {start:g}")
            if joined and start <= joined[-1][1]:
                joined[-1] = (joined[-1][0], max(joined[-1][1], end))
            else:
                joined.append((start, end))
        if not joined:
            raise ValueError("a window needs at least one interval")
        return TimeWindow(tuple(joined))

    @property
    def start(self) -> float:
        """First instant of the window."""
        return self.intervals[0][0]

    @property
    def end(self) -> float:
        """Last instant of the window."""
        return self.intervals[-1][1]

    @property
    def length(self) -> float:
        """Total duration in seconds."""
        return math.fsum(e - s for s, e in self.intervals)

    def contains(self, t: float) -> bool:
        """Tell whether instant ``t`` belongs to the window."""
        return any(s <= t <= e for s, e in self.intervals)

    def overlaps(self, other: TimeWindow) -> bool:
        """Tell whether the windows share an instant."""
        return any(
            max(a, c) <= min(b, d)
            for a, b in self.intervals
            for c, d in other.intervals
        )

    def without(self, other: TimeWindow) -> TimeWindow | None:
        """Take the other window out, or None when nothing is left.

        The remaining intervals stay closed, so an instant at which the
        other window starts or ends still belongs to the result.
        """
        left: list[tuple[float, float]] = []
        for start, end in self.intervals:
            if start == end:
                if not other.contains(start):
                    left.append((start, end))
                continue
            at = start
            for c, d in other.intervals:
                if d < at or c > end:
                    continue
                if c > at:
                    left.append((at, c))
                at = max(at, d)
            if at < end:
                left.append((at, end))
        return TimeWindow(tuple(left)) if left else None


@dataclass(frozen=True)
class Always:
    """The condition holds at every instant of the window."""

    window: TimeWindow
    condition: Condition


@dataclass(frozen=True)
class Eventually:
    """The condition holds at some instant of the window."""

    window: TimeWindow
    condition: Condition


@dataclass(frozen=True)
class Respond:
    """Whenever the trigger holds, the response follows in time.

    For every instant ``t`` of the window at which ``trigger`` holds,
    ``response`` holds at some instant of ``[t, t + within_s]``.
    """

    window: TimeWindow
    trigger: Condition
    response: Condition
    within_s: float


@dataclass(frozen=True)
class AllOf:
    """Every timed formula holds, each one in its own time."""

    parts: tuple[Timed, ...]


Timed = Always | Eventually | Respond | AllOf


def conditions(formula: Timed) -> Iterator[Condition]:
    """Yield the conditions of a timed formula."""
    match formula:
        case AllOf(parts):
            for part in parts:
                yield from conditions(part)
        case Respond():
            yield formula.trigger
            yield formula.response
        case _:
            yield formula.condition


def _past(formula: Timed | Condition) -> Iterator[ReachedBefore]:
    match formula:
        case Always() | Eventually() | Respond() | AllOf():
            for condition in conditions(formula):
                yield from _past(condition)
        case Not(part):
            yield from _past(part)
        case And(parts) | Or(parts) | CountAtLeast(_, parts):
            for item in parts:
                yield from _past(item)
        case ReachedBefore():
            yield formula
        case _:
            return


def atoms(formula: Timed | Condition) -> Iterator[Atom]:
    """Yield the atomic conditions, in order of appearance."""
    match formula:
        case Always() | Eventually() | Respond() | AllOf():
            for condition in conditions(formula):
                yield from atoms(condition)
        case Not(part):
            yield from atoms(part)
        case And(parts) | Or(parts) | CountAtLeast(_, parts):
            for item in parts:
                yield from atoms(item)
        case ReachedBefore(vehicle, region, event):
            yield Inside(vehicle, region)
            yield event
        case _:
            yield formula


def atom_vehicles(atom: Atom) -> tuple[str, ...]:
    """Vehicles named by an atomic condition: one or two."""
    if isinstance(atom, Apart | Near):
        return (atom.first, atom.second)
    return (atom.vehicle,)


def vehicles_of(formula: Timed | Condition) -> tuple[str, ...]:
    """Vehicles the formula depends on, in order of appearance."""
    names = (v for atom in atoms(formula) for v in atom_vehicles(atom))
    return tuple(dict.fromkeys(names))


def needs_absolute_position(formula: Timed | Condition) -> bool:
    """Tell whether a forged position of the whole group could mislead it.

    A false satellite signal can move every vehicle of a group together.
    Distances between them stay right, but regions and altitudes do not.
    """
    return any(
        isinstance(atom, Inside)
        or (isinstance(atom, AtLeast | AtMost) and atom.quantity == ALTITUDE)
        for atom in atoms(formula)
    )
