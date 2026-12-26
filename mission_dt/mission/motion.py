"""When a condition holds along the true motion of the vehicles (ADR 0009).

The true state is known at samples, 20 ms apart. Between two samples each
vehicle is taken to move in a straight line at constant speed, and its
altitude and signals to change at a constant rate (decision D157). The
instants at which a condition starts or stops holding are then solved for,
not searched on a grid, so a corner cut between two samples is seen.
"""

from __future__ import annotations

import bisect
import itertools
import math
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass

from ..record.format import TrueState
from .geometry import Corridor, LocalFrame, Place, Point
from .objectives import (
    ALTITUDE,
    And,
    Apart,
    AtLeast,
    AtMost,
    Atom,
    Condition,
    CountAtLeast,
    Inside,
    Near,
    Not,
    Or,
    ReachedBefore,
)
from .timesets import Span, TimeSet, at_least

MAX_GAP_S = 0.1
"""Longest time without a true state that the straight line may cover."""

TOUCH_M = 1e-7
"""Rounding allowance: a tenth of a micrometre from a border is on it."""


class MotionError(ValueError):
    """Raised when the true state is missing where it is needed."""


@dataclass(frozen=True)
class Track:
    """True motion of one vehicle; times count from the mission start."""

    vehicle: str
    times: tuple[float, ...]
    points: tuple[tuple[float, float, float], ...]  # east, north, altitude
    signals: Mapping[str, tuple[float, ...]]

    @staticmethod
    def of(
        vehicle: str,
        states: Sequence[TrueState],
        frame: LocalFrame,
        t0: float,
        max_gap_s: float = MAX_GAP_S,
    ) -> Track:
        """Build the track, or raise :class:`MotionError`.

        A vehicle that starts up to ``max_gap_s`` after the mission is
        taken to have stood at its first state until then.
        """
        if not states:
            raise MotionError(f"no true state of {vehicle}")
        times = [s.t - t0 for s in states]
        if times[0] > max_gap_s:
            raise MotionError(
                f"no true state of {vehicle} before {times[0]:.2f} s"
            )
        for a, b in itertools.pairwise(times):
            if b <= a:
                raise MotionError(f"two true states of {vehicle} at {a:.3f} s")
            if b - a > max_gap_s and b > 0:
                raise MotionError(
                    f"no true state of {vehicle} from {a:.2f} to {b:.2f} s"
                )
        points = [(*frame.to_local(s.lat, s.lon), s.alt) for s in states]
        names = set(states[0].signals).intersection(
            *(s.signals for s in states)
        )
        signals = {n: [s.signals[n] for s in states] for n in sorted(names)}
        if times[0] > 0:
            times.insert(0, 0.0)
            points.insert(0, points[0])
            for values in signals.values():
                values.insert(0, values[0])
        return Track(
            vehicle,
            tuple(times),
            tuple(points),
            {n: tuple(v) for n, v in signals.items()},
        )

    @property
    def end(self) -> float:
        """Time of the last true state."""
        return self.times[-1]

    def quantity(self, name: str) -> Sequence[float]:
        """Altitude or a signal at every sample."""
        if name == ALTITUDE:
            return [p[2] for p in self.points]
        if name not in self.signals:
            raise MotionError(f"no true value of {name} for {self.vehicle}")
        return self.signals[name]

    def value(self, name: str, t: float) -> float:
        """Altitude or a signal at an instant of the track."""
        if name == ALTITUDE:
            return self.at(t)[2]
        values = self.quantity(name)
        i = bisect.bisect_right(self.times, t) - 1
        if i >= len(self.times) - 1:
            return values[-1]
        a, b = self.times[i], self.times[i + 1]
        return values[i] + (t - a) / (b - a) * (values[i + 1] - values[i])

    def at(self, t: float) -> tuple[float, float, float]:
        """Position at an instant between the first and the last sample."""
        i = bisect.bisect_right(self.times, t) - 1
        if i >= len(self.times) - 1:
            return self.points[-1]
        a, b = self.times[i], self.times[i + 1]
        u = (t - a) / (b - a)
        p, q = self.points[i], self.points[i + 1]
        return (
            p[0] + u * (q[0] - p[0]),
            p[1] + u * (q[1] - p[1]),
            p[2] + u * (q[2] - p[2]),
        )


class Motion:
    """Known motion of every vehicle, from 0 to the last common sample."""

    def __init__(self, tracks: Iterable[Track]) -> None:
        self.tracks = {track.vehicle: track for track in tracks}
        self.end = min((t.end for t in self.tracks.values()), default=0.0)
        self.domain = TimeSet.closed([(0.0, self.end)])
        self._known: dict[Atom, TimeSet] = {}

    def when(self, condition: Condition) -> TimeSet:
        """Instants of the known motion at which the condition holds."""
        match condition:
            case Not(part):
                return self.when(part).missing_in(self.domain)
            case And(parts):
                return at_least(len(parts), [self.when(p) for p in parts])
            case Or(parts):
                return at_least(1, [self.when(p) for p in parts])
            case CountAtLeast(count, parts):
                return at_least(count, [self.when(p) for p in parts])
            case ReachedBefore(vehicle, region, event):
                arrival = self.when(Inside(vehicle, region)).first
                happened = self.when(event).first
                if arrival is None or (
                    happened is not None and happened < arrival
                ):
                    return TimeSet(())
                return TimeSet.of([(arrival, (self.end, 1))])
            case _:
                if condition not in self._known:
                    found = TimeSet.of(self._spans(condition))
                    self._known[condition] = found & self.domain
                return self._known[condition]

    def margin(self, condition: Condition, t: float) -> float | None:
        """How far the condition is from changing, negative when it fails.

        In metres for places and distances, in the unit of the signal
        otherwise: the smallest one of an "and", the largest one of an
        "or". None when the condition looks at the past, which has no
        distance.
        """
        match condition:
            case Not(part):
                inner = self.margin(part, t)
                return None if inner is None else -inner
            case And(parts):
                return self._ranked(parts, len(parts), t)
            case Or(parts):
                return self._ranked(parts, 1, t)
            case CountAtLeast(count, parts):
                return self._ranked(parts, count, t)
            case ReachedBefore():
                return None
            case Inside(vehicle, region):
                return region.margin(self._track(vehicle).at(t)[:2])
            case Apart(first, second, distance):
                return self._gap(first, second, t) - distance
            case Near(first, second, distance):
                return distance - self._gap(first, second, t)
            case AtLeast(vehicle, name, bound):
                return self._track(vehicle).value(name, t) - bound
            case AtMost(vehicle, name, bound):
                return bound - self._track(vehicle).value(name, t)

    def _ranked(
        self, parts: Sequence[Condition], count: int, t: float
    ) -> float | None:
        """Return the margin that ``count`` of the parts reach or pass."""
        margins = [self.margin(p, t) for p in parts]
        known = [m for m in margins if m is not None]
        if len(known) < len(margins):
            return None
        return sorted(known, reverse=True)[count - 1]

    def _gap(self, first: str, second: str, t: float) -> float:
        return math.dist(self._track(first).at(t), self._track(second).at(t))

    def _track(self, vehicle: str) -> Track:
        if vehicle not in self.tracks:
            raise MotionError(f"no true state of {vehicle}")
        return self.tracks[vehicle]

    def _spans(self, atom: Atom) -> Iterator[Span]:
        match atom:
            case Inside(vehicle, region):
                yield from _inside(self._track(vehicle), region)
            case AtLeast(vehicle, name, bound):
                track = self._track(vehicle)
                values = [v - bound for v in track.quantity(name)]
                yield from _not_negative(track.times, values)
            case AtMost(vehicle, name, bound):
                track = self._track(vehicle)
                values = [bound - v for v in track.quantity(name)]
                yield from _not_negative(track.times, values)
            case Apart(first, second, distance):
                yield from _distance(
                    self._track(first), self._track(second), distance, True
                )
            case Near(first, second, distance):
                yield from _distance(
                    self._track(first), self._track(second), distance, False
                )


def _span(a: float, b: float, u: float, v: float) -> Span:
    """Return the closed span between two fractions of a step."""
    start = a if u <= 0 else a + u * (b - a)
    end = b if v >= 1 else a + v * (b - a)
    return ((start, 0), (max(start, end), 1))


def _not_negative(
    times: Sequence[float], values: Sequence[float]
) -> Iterator[Span]:
    for i, (a, b) in enumerate(itertools.pairwise(times)):
        m, n = values[i], values[i + 1]
        if m >= 0 and n >= 0:
            yield ((a, 0), (b, 1))
        elif m >= 0:
            yield _span(a, b, 0, m / (m - n))
        elif n >= 0:
            yield _span(a, b, m / (m - n), 1)


def _roots(a: float, half_b: float, c: float) -> tuple[float, float] | None:
    """Real roots of a u^2 + 2 half_b u + c, in order; a is positive."""
    square = half_b * half_b - a * c
    if square < 0:
        return None
    # The larger sum first, then the product: no loss of digits.
    big = -(half_b + math.copysign(math.sqrt(square), half_b))
    if big == 0:
        return (0.0, 0.0)
    r, s = big / a, c / big
    return (min(r, s), max(r, s))


def _distance(
    first: Track, second: Track, distance_m: float, apart: bool
) -> Iterator[Span]:
    end = min(first.end, second.end)
    times = sorted(
        {t for t in first.times + second.times if 0 <= t <= end} | {0.0, end}
    )
    offsets = [
        tuple(p - q for p, q in zip(x, y, strict=True))
        for x, y in zip(
            _along(first, times), _along(second, times), strict=True
        )
    ]
    for i, (a, b) in enumerate(itertools.pairwise(times)):
        d, e = offsets[i], offsets[i + 1]
        m = math.hypot(*d) - distance_m
        n = math.hypot(*e) - distance_m
        step = math.dist(d, e)
        if step == 0 or m > step or m < -step:  # the border is out of reach
            if (m >= 0) if apart else (m <= 0):
                yield ((a, 0), (b, 1))
            continue
        roots = _roots(
            step * step,
            sum(x * (y - x) for x, y in zip(d, e, strict=True)),
            sum(x * x for x in d) - distance_m * distance_m,
        )
        if apart:
            if roots is None:
                yield ((a, 0), (b, 1))
                continue
            low, high = roots
            if low >= 0:
                yield _span(a, b, 0, min(low, 1))
            if high <= 1:
                yield _span(a, b, max(high, 0), 1)
            if m >= 0:
                yield ((a, 0), (a, 1))
            if n >= 0:
                yield ((b, 0), (b, 1))
        elif roots is not None and roots[0] <= 1 and roots[1] >= 0:
            yield _span(a, b, roots[0], roots[1])


def _along(
    track: Track, times: Sequence[float]
) -> Iterator[tuple[float, float, float]]:
    known = dict(zip(track.times, track.points, strict=True))
    for t in times:
        yield known[t] if t in known else track.at(t)


def _inside(track: Track, region: Place) -> Iterator[Span]:
    margins = [region.margin((p[0], p[1])) for p in track.points]
    for i, (a, b) in enumerate(itertools.pairwise(track.times)):
        p, q = track.points[i][:2], track.points[i + 1][:2]
        step = math.dist(p, q)
        if margins[i] > step:
            yield ((a, 0), (b, 1))
            continue
        if margins[i] < -step - TOUCH_M:
            continue
        cuts = sorted({0.0, 1.0, *_crossings(p, q, region)})
        for u in cuts:
            if _in(region, p, q, u):
                yield _span(a, b, u, u) if u < 1 else ((b, 0), (b, 1))
        for u, v in itertools.pairwise(cuts):
            if _in(region, p, q, (u + v) / 2):
                yield _span(a, b, u, v)


def _in(region: Place, p: Point, q: Point, u: float) -> bool:
    point = (p[0] + u * (q[0] - p[0]), p[1] + u * (q[1] - p[1]))
    return region.margin(point) >= -TOUCH_M


def _crossings(p: Point, q: Point, region: Place) -> Iterator[float]:
    """Fractions of the step from p to q at which it may meet the border."""
    if p == q:
        return
    if isinstance(region, Corridor):
        found = _corridor_crossings(p, q, region)
    else:
        corners = region.vertices
        edges = zip(corners, corners[1:] + corners[:1], strict=True)
        found = itertools.chain.from_iterable(
            _line_crossings(p, q, c, d, 0.0) for c, d in edges
        )
    yield from (u for u in found if 0 < u < 1)


def _line_crossings(
    p: Point, q: Point, c: Point, d: Point, offset: float
) -> Iterator[float]:
    """Where the step meets the line c-d moved sideways by the offset.

    The whole line counts, also beyond c and d: a cut too many is
    harmless, since each piece is tested. A step along the line itself
    has no crossing; the ends of the edge are cut by its neighbours.
    """
    length = math.dist(c, d)
    nx, ny = (c[1] - d[1]) / length, (d[0] - c[0]) / length
    m = (p[0] - c[0]) * nx + (p[1] - c[1]) * ny - offset
    n = (q[0] - c[0]) * nx + (q[1] - c[1]) * ny - offset
    if m != n:
        yield m / (m - n)


def _corridor_crossings(
    p: Point, q: Point, region: Corridor
) -> Iterator[float]:
    half = region.width_m / 2
    dx, dy = q[0] - p[0], q[1] - p[1]
    square = dx * dx + dy * dy
    for c in region.path:
        x, y = p[0] - c[0], p[1] - c[1]
        ahead = x * dx + y * dy
        yield from _roots(square, ahead, x * x + y * y - half * half) or ()
        # The closest point too: a step along the straight border enters
        # it there, where rounding may hide the double root.
        yield -ahead / square
    for c, d in itertools.pairwise(region.path):
        yield from _line_crossings(p, q, c, d, half)
        yield from _line_crossings(p, q, c, d, -half)
