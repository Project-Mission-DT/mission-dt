"""Regions and the local frame of a mission (ADR 0008).

Positions are metres east and north of the mission's origin. A place is
a closed polygon, convex or not, or a corridor around a path. Its margin
at a point is positive inside, negative outside and changes by at most
one metre when the point moves one metre.
"""

from __future__ import annotations

import heapq
import itertools
import math
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from functools import cached_property

from ..model import M_PER_DEG

Point = tuple[float, float]


@dataclass(frozen=True)
class LocalFrame:
    """Conversion of latitude and longitude to metres from the origin.

    Uses the same metres per degree as the core and the virtual agents
    (``model.M_PER_DEG``), so distances agree with theirs. The constant
    differs from the ellipsoid by less than 1% at the latitudes of the
    project; a mission over many kilometres needs another conversion.
    """

    lat_deg: float
    lon_deg: float

    def to_local(self, lat_deg: float, lon_deg: float) -> Point:
        """Metres east and north of the origin."""
        north = (lat_deg - self.lat_deg) * M_PER_DEG
        scale = M_PER_DEG * math.cos(math.radians(self.lat_deg))
        return ((lon_deg - self.lon_deg) * scale, north)


def _segment_distance(p: Point, a: Point, b: Point) -> float:
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    length2 = dx * dx + dy * dy
    if length2 == 0.0:  # points too close for the square to be above zero
        return math.hypot(p[0] - ax, p[1] - ay)
    u = ((p[0] - ax) * dx + (p[1] - ay) * dy) / length2
    u = min(1.0, max(0.0, u))
    return math.hypot(p[0] - ax - u * dx, p[1] - ay - u * dy)


def _turn(a: Point, b: Point, c: Point) -> float:
    """Twice the signed area of a triangle: positive for a left turn."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _within(a: Point, b: Point, p: Point) -> bool:
    """Tell whether ``p``, on the line of a and b, lies between them."""
    return min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and (
        min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    )


def _segments_meet(a: Point, b: Point, c: Point, d: Point) -> bool:
    t1, t2 = _turn(a, b, c), _turn(a, b, d)
    t3, t4 = _turn(c, d, a), _turn(c, d, b)
    if ((t1 > 0) != (t2 > 0)) and ((t3 > 0) != (t4 > 0)) and t1 and t2:
        return True
    return (
        (t1 == 0 and _within(a, b, c))
        or (t2 == 0 and _within(a, b, d))
        or (t3 == 0 and _within(c, d, a))
        or (t4 == 0 and _within(c, d, b))
    )


def polygon_problem(vertices: Sequence[Point]) -> str | None:
    """Say why the vertices are not a simple polygon, or None if they are."""
    n = len(vertices)
    if n < 3:
        return "needs at least 3 vertices"
    for i in range(n):
        if vertices[i] == vertices[(i + 1) % n]:
            return f"vertex {i + 1} is repeated"
    for i in range(n):
        a, b = vertices[i], vertices[(i + 1) % n]
        c = vertices[(i + 2) % n]
        # Neighbouring edges share b; they may not fold back on each other.
        folds = (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])
        if _turn(a, b, c) == 0 and folds < 0:
            return f"the border folds back at vertex {(i + 1) % n + 1}"
        for j in range(i + 2, n):
            if (j + 1) % n == i:
                continue
            if _segments_meet(a, b, vertices[j], vertices[(j + 1) % n]):
                return f"edges {i + 1} and {j + 1} cross or touch"
    return None


@dataclass(frozen=True)
class Region:
    """A named polygon, given by its vertices in order (either way round)."""

    name: str
    vertices: tuple[Point, ...]

    def __post_init__(self) -> None:
        problem = polygon_problem(self.vertices)
        if problem:
            raise ValueError(f"region {self.name}: {problem}")

    def _edges(self) -> Iterator[tuple[Point, Point]]:
        previous = self.vertices[-1]
        for vertex in self.vertices:
            yield previous, vertex
            previous = vertex

    def margin(self, point: Point) -> float:
        """Signed distance to the border in metres, positive inside."""
        x, y = point
        inside = False
        nearest = math.inf
        for a, b in self._edges():
            nearest = min(nearest, _segment_distance(point, a, b))
            if (a[1] > y) != (b[1] > y):
                cross = a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0])
                if x < cross:
                    inside = not inside
        return nearest if inside else -nearest

    @cached_property
    def widest_point(self) -> tuple[Point, float]:
        """Inner point farthest from the border, and its margin.

        The margin is that of the point returned, and the largest one in
        the region is at most 1 cm, or 0.1% of the region's size, above
        it. The search divides the bounding box and drops every square
        whose centre plus half a diagonal cannot do better.
        """
        xs = [v[0] for v in self.vertices]
        ys = [v[1] for v in self.vertices]
        left, right, low, high = min(xs), max(xs), min(ys), max(ys)
        size = max(right - left, high - low)
        precision = max(0.01, 0.001 * size)
        half = size / 2
        center = ((left + right) / 2, (low + high) / 2)
        best, best_margin = center, self.margin(center)
        heap = [(-(best_margin + half * math.sqrt(2)), center, half)]
        while heap:
            bound, (cx, cy), half = heapq.heappop(heap)
            if -bound <= best_margin + precision:
                break
            half /= 2
            for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                p = (cx + sx * half, cy + sy * half)
                margin = self.margin(p)
                if margin > best_margin:
                    best, best_margin = p, margin
                reach = margin + half * math.sqrt(2)
                if reach > best_margin + precision:
                    heapq.heappush(heap, (-reach, p, half))
        return best, best_margin

    def share_beyond(self, distance_m: float) -> float:
        """Share of the area farther than this from the border, 0 to 1.

        Estimated on a grid of 64 by 64 points over the bounding box.
        """
        n = 64
        xs = [v[0] for v in self.vertices]
        ys = [v[1] for v in self.vertices]
        step_x = (max(xs) - min(xs)) / n
        step_y = (max(ys) - min(ys)) / n
        margins = [
            self.margin(
                (min(xs) + (i + 0.5) * step_x, min(ys) + (j + 0.5) * step_y)
            )
            for i in range(n)
            for j in range(n)
        ]
        inside = [m for m in margins if m > 0]
        if not inside:
            return 0.0
        return sum(m > distance_m for m in inside) / len(inside)


@dataclass(frozen=True)
class Corridor:
    """Every point within half a width of a path, ends included.

    The path is a line through points in order. It may cross itself or
    come back over the same way. The margin is half the width less the
    distance to the path. Where two stretches overlap, it is smaller than
    the distance to the border, so it never promises too much room.
    """

    name: str
    path: tuple[Point, ...]
    width_m: float

    def __post_init__(self) -> None:
        if len(self.path) < 2:
            raise ValueError(f"region {self.name}: needs at least 2 points")
        for i, (a, b) in enumerate(itertools.pairwise(self.path), start=1):
            if a == b:
                raise ValueError(f"region {self.name}: point {i} is repeated")

    def margin(self, point: Point) -> float:
        """Half the width less the distance to the path."""
        distance = min(
            _segment_distance(point, a, b)
            for a, b in itertools.pairwise(self.path)
        )
        return self.width_m / 2 - distance

    @property
    def widest_point(self) -> tuple[Point, float]:
        """A point of the path; all of them have the same margin."""
        return self.path[0], self.width_m / 2


Place = Region | Corridor
"""Where an objective can ask a vehicle to be."""
