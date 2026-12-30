"""Where the vehicles of a group go when nothing special happens.

The place is shared by three groups, 120 degrees for each one. A group
goes around the island inside its sector: the boats in the water, two
quadcopters near the shore and one over the land. Lanes bend around the
forbidden areas that lie on them.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, field, replace

from experiments.x1.draw import Draw
from mission_dt.mission.geometry import Point

from .shape import Shape, polar

FLIGHT = "flight"
NAVIGATION = "navigation"
FORBIDS = (FLIGHT, NAVIGATION)

HALF_TIME_S = 150.0
SWEEP = math.radians(38.0)
"""A group starts this far before the middle of its sector, and ends this
far after it."""

SECTOR = math.radians(60.0)
"""Half of a sector."""

AHEAD = math.radians(4.0)
"""The second boat and the third quadcopter go a little ahead."""

PLACE_M = 30.0
"""Distance from the shore to the places on land."""

HALF_M = 15.0
"""Half side of those places."""

ZONE_M = {FLIGHT: (25.0, 40.0), NAVIGATION: (10.0, 20.0)}
"""Radius of the forbidden areas (decision D204)."""

ZONE_SIDES = 16
CORRIDOR_M = 40.0


@dataclass(frozen=True)
class Zone:
    """A forbidden area: a circle where nothing may fly, or navigate."""

    group: str
    forbids: str
    center: Point
    radius_m: float

    def vertices(self) -> tuple[Point, ...]:
        """Polygon around the circle: it holds the whole circle."""
        far = self.radius_m / math.cos(math.pi / ZONE_SIDES)
        x, y = self.center
        return tuple(
            (
                x + far * math.cos(2 * math.pi * i / ZONE_SIDES),
                y + far * math.sin(2 * math.pi * i / ZONE_SIDES),
            )
            for i in range(ZONE_SIDES)
        )


def _no_bend(_local: float) -> float:
    return 0.0


Bend = Callable[[float], float]


@dataclass(frozen=True)
class Course:
    """The course of one group.

    ``middle`` is the direction of the middle of its sector and ``turn``
    is 1 when the groups go counter-clockwise, -1 otherwise. A *local*
    angle counts from the middle, positive ahead.
    """

    shape: Shape
    middle: float
    turn: int
    wide_first: bool
    zone: Zone | None = None
    leader_bend: Bend = field(default=_no_bend, compare=False)
    boat_bend: Bend = field(default=_no_bend, compare=False)
    quad_bend: Bend = field(default=_no_bend, compare=False)

    # ------------------------------------------------------ directions
    def angle(self, local: float) -> float:
        """Direction from the centre, for a local angle."""
        return self.middle + self.turn * local

    def local_at(self, t: float) -> float:
        """Local angle of the leader at time ``t``."""
        return SWEEP * (t - HALF_TIME_S) / HALF_TIME_S

    def time_at(self, local: float) -> float:
        """Time at which the leader passes a local angle."""
        return HALF_TIME_S * (1.0 + local / SWEEP)

    # ----------------------------------------------------------- lanes
    def _water(self, local: float) -> float:
        return self.shape.water.at(self.angle(local))

    def _leader_straight(self, local: float) -> float:
        water = self._water(local)
        island = self.shape.island.at(self.angle(local))
        return water - min(80.0, 0.7 * (water - island))

    def _boat_straight(self, local: float) -> float:
        return (self._leader_straight(local) + self._water(local)) / 2

    def _quad_straight(self, local: float) -> float:
        """Lane over land, with a step from 70 to 40 m of the shore."""
        u = min(1.0, max(0.0, 0.5 + local / math.radians(10.0)))
        s = u * u * (3.0 - 2.0 * u)
        first, last = (70.0, 40.0) if self.wide_first else (40.0, 70.0)
        return self._water(local) + first + (last - first) * s

    def quad_far(self, local: float, s: float) -> float:
        """Lane over land with the step made to a share ``s``."""
        first, last = (70.0, 40.0) if self.wide_first else (40.0, 70.0)
        return self._water(local) + first + (last - first) * s

    def leader(self, local: float) -> Point:
        """Place of the leader at a local angle."""
        r = self._leader_straight(local) - self.leader_bend(local)
        return polar(r, self.angle(local))

    def boat(self, local: float) -> Point:
        """Lane of the second boat."""
        r = self._boat_straight(local) - self.boat_bend(local)
        return polar(r, self.angle(local))

    def quad(self, local: float) -> Point:
        """Lane of the third quadcopter."""
        r = self._quad_straight(local) - self.quad_bend(local)
        return polar(r, self.angle(local))

    def beside(self, t: float, out: float, ahead: float) -> Point:
        """Place given in the frame of the leader: outwards and ahead."""
        local = self.local_at(t)
        x, y = self.leader(local)
        a = self.angle(local)
        return (
            x + out * math.cos(a) - self.turn * ahead * math.sin(a),
            y + out * math.sin(a) + self.turn * ahead * math.cos(a),
        )

    def shore_room(self, t: float) -> float:
        """Distance from the leader to the outer shore."""
        local = self.local_at(t)
        return self._water(local) - math.hypot(*self.leader(local))

    # ---------------------------------------------------------- places
    def places(self) -> dict[str, Point]:
        """Centres of the four places on land."""
        near = min(self._water(math.radians(d)) for d in range(-40, 45, 5))
        step = max(math.radians(15.0), 50.0 / (near + PLACE_M))
        locals_ = {
            "survey": -1.3 * step,
            "visit": 0.0,
            "base-a": step,
            "base-b": 2.0 * step,
        }
        return {
            name: polar(self._water(a) + PLACE_M, self.angle(a))
            for name, a in locals_.items()
        }

    def square(self, center: Point) -> tuple[Point, ...]:
        """Square around a place, turned towards the centre."""
        a = math.atan2(center[1], center[0])
        c, s = HALF_M * math.cos(a), HALF_M * math.sin(a)
        x, y = center
        return (
            (x + c - s, y + s + c),
            (x - c - s, y - s + c),
            (x - c + s, y - s - c),
            (x + c + s, y + s - c),
        )

    def sector(self) -> tuple[Point, ...]:
        """Polygon of the sector, from the centre to the end of the land."""
        arc = [math.radians(d) for d in range(-60, 61, 10)]
        return (
            (0.0, 0.0),
            *(
                polar(self.shape.land.at(self.middle + a), self.middle + a)
                for a in arc
            ),
        )

    def beyond_edge(self, ahead: bool, radius: float, far: float) -> Point:
        """Point past the edge of the sector, ``far`` metres after it."""
        side = self.turn if ahead else -self.turn
        a = self.middle + side * SECTOR
        x, y = polar(radius, a)
        return x - side * far * math.sin(a), y + side * far * math.cos(a)

    def lane_points(self, lane: Callable[[float], Point]) -> list[Point]:
        """Points of a corridor along a lane, past both ends."""
        return [lane(math.radians(d)) for d in range(-50, 56, 5)]


def _bump(center: float, half: float, depth: float) -> Bend:
    """Smooth bend of a lane around a local angle."""

    def bend(local: float) -> float:
        u = (local - center) / half
        return depth * math.cos(u * math.pi / 2) ** 2 if abs(u) < 1 else 0.0

    return bend


def _bent(
    lane: Callable[[float], float],
    course: Course,
    zone: Zone,
    local: float,
    clear: float,
    cut: float,
) -> Bend:
    """Bend that keeps a lane ``clear`` metres away from a zone."""
    radius = lane(local)
    half = (zone.radius_m + clear + 30.0) / radius
    depth = cut + clear
    while True:
        bend = _bump(local, half, depth)
        nearest = min(
            math.dist(polar(lane(a) - bend(a), course.angle(a)), zone.center)
            for a in (local + half * i / 20 for i in range(-20, 21))
        )
        if nearest >= zone.radius_m + clear - 0.5 or depth > cut + clear + 20:
            return bend
        depth += 1.0


def with_zone(course: Course, group: str, forbids: str, draw: Draw) -> Course:
    """Put a forbidden area on a lane of the group, and bend the lane."""
    radius = draw.between(*ZONE_M[forbids])
    if forbids == FLIGHT:
        side = -1.0 if course.wide_first else 1.0
        local = side * math.radians(draw.between(17.0, 22.0))
        cut, clear = draw.between(5.0, 15.0), draw.between(20.0, 30.0)
        lane = course._quad_straight
    else:
        local = math.radians(draw.between(-18.0, 18.0))
        cut, clear = draw.between(3.0, 6.0), draw.between(10.0, 12.0)
        lane = course._boat_straight
    center = polar(lane(local) + radius - cut, course.angle(local))
    zone = Zone(group, forbids, center, radius)
    bend = _bent(lane, course, zone, local, clear, cut)
    if forbids == FLIGHT:
        return replace(course, zone=zone, quad_bend=bend)

    def leader(a: float) -> float:
        """Move the leader too, where the second boat comes near."""
        room = course._boat_straight(a) - course._leader_straight(a)
        return max(0.0, bend(a) - (room - 29.0))

    return replace(course, zone=zone, boat_bend=bend, leader_bend=leader)
