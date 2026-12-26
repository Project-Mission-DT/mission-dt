"""Routes of the vehicles of a mission, read from a TOML file.

A route is a closed list of points, in metres east and north of the
mission's origin, at one altitude. The vehicle starts at the first point
and repeats the route until the mission ends. ``configs/flights/`` holds
examples.

A track says where the vehicle must be at each time instead: a list of
``[time_s, east_m, north_m, altitude_m]`` under ``[tracks.<vehicle>]``.
Between two rows it moves in a straight line. With tracks, what happens
in a flight and when is known before it starts, as experiment X1 needs.
A track may also bring ``signals``, such as the battery, as lists of
``[time_s, value]``: the simulators have no true value for them.
"""

from __future__ import annotations

import bisect
import itertools
import math
import tomllib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..mission import MissionSpec
from ..mission.geometry import Point
from ..model import M_PER_DEG

SURFACE = "surface"
MIN_POINTS = 2


class PlanError(ValueError):
    """Raised when the routes do not fit the mission."""


@dataclass(frozen=True)
class Route:
    """Closed route of one vehicle: points in degrees, altitude in metres."""

    points_deg: tuple[Point, ...]
    altitude_m: float

    @property
    def heading_deg(self) -> float:
        """Direction from the first point to the second, from north."""
        (lat0, lon0), (lat1, lon1) = self.points_deg[:2]
        east = (lon1 - lon0) * math.cos(math.radians(lat0))
        return math.degrees(math.atan2(east, lat1 - lat0)) % 360.0


Row = tuple[float, ...]


def _at(rows: Sequence[Row], t: float) -> tuple[Row, Row]:
    """Values and rates at time ``t``; before and after the rows it rests."""
    if t <= rows[0][0] or t >= rows[-1][0]:
        values = rows[0][1:] if t <= rows[0][0] else rows[-1][1:]
        return values, (0.0,) * len(values)
    i = bisect.bisect_right(rows, t, key=lambda row: row[0])
    (t0, *a), (t1, *b) = rows[i - 1], rows[i]
    rates = tuple((y - x) / (t1 - t0) for x, y in zip(a, b, strict=True))
    return (
        tuple(x + r * (t - t0) for x, r in zip(a, rates, strict=True)),
        rates,
    )


@dataclass(frozen=True)
class Goal:
    """Where a vehicle must be at one instant, and its velocity there."""

    lat: float
    lon: float
    altitude_m: float
    east_mps: float
    north_mps: float
    up_mps: float


@dataclass(frozen=True)
class TimedTrack:
    """Place of one vehicle at each time, in metres from the origin."""

    rows: tuple[Row, ...]
    origin_deg: Point
    signals: Mapping[str, tuple[Row, ...]] = field(default_factory=dict)

    @property
    def points_deg(self) -> tuple[Point, ...]:
        """First place, as the start of the simulator."""
        goal = self.goal(self.rows[0][0])
        return ((goal.lat, goal.lon),)

    @property
    def altitude_m(self) -> float:
        """Altitude at the start."""
        return self.rows[0][3]

    @property
    def heading_deg(self) -> float:
        """Direction of the first movement, from north."""
        first = self.rows[0]
        for row in self.rows[1:]:
            east, north = row[1] - first[1], row[2] - first[2]
            if math.hypot(east, north) > 1.0:
                return math.degrees(math.atan2(east, north)) % 360.0
        return 0.0

    def goal(self, t: float) -> Goal:
        """Place and velocity ``t`` seconds after the start."""
        (east, north, up), (ve, vn, vu) = _at(self.rows, t)
        lat0, lon0 = self.origin_deg
        scale = M_PER_DEG * math.cos(math.radians(lat0))
        return Goal(
            lat0 + north / M_PER_DEG, lon0 + east / scale, up, ve, vn, vu
        )

    def signals_at(self, t: float) -> dict[str, float]:
        """Value of each signal ``t`` seconds after the start."""
        return {
            name: _at(rows, t)[0][0] for name, rows in self.signals.items()
        }


def to_degrees(mission: MissionSpec, point: Point) -> Point:
    """Latitude and longitude of a point given in metres."""
    east, north = point
    frame = mission.frame
    scale = M_PER_DEG * math.cos(math.radians(frame.lat_deg))
    return (frame.lat_deg + north / M_PER_DEG, frame.lon_deg + east / scale)


def parse_routes(
    data: Mapping[str, Any], mission: MissionSpec
) -> dict[str, Route | TimedTrack]:
    """Check the ``[routes]`` or ``[tracks]`` table: one per vehicle."""
    parse: Callable[[str, Any, MissionSpec], Route | TimedTrack]
    kind, parse = "routes", _parse_route
    if "tracks" in data:
        kind, parse = "tracks", _parse_track
    table = data.get(kind)
    if not isinstance(table, Mapping):
        raise PlanError("the file has no [routes] or [tracks] table")
    missing = [v for v in mission.vehicles if v not in table]
    unknown = [v for v in table if v not in mission.vehicles]
    if missing or unknown:
        raise PlanError(
            f"vehicles without a route: {missing}; unknown vehicles: {unknown}"
        )
    return {
        name: parse(name, table[name], mission) for name in mission.vehicles
    }


def _parse_route(name: str, item: Any, mission: MissionSpec) -> Route:
    try:
        points = [(float(e), float(n)) for e, n in item["points_m"]]
        altitude = float(item.get("altitude_m", 0.0))
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise PlanError(f"route of {name}: {exc!r}") from exc
    if len(points) < MIN_POINTS:
        raise PlanError(f"route of {name}: at least {MIN_POINTS} points")
    if not all(map(math.isfinite, (altitude, *sum(points, ())))):
        raise PlanError(f"route of {name}: numbers must be finite")
    surface = mission.vehicles[name].domain == SURFACE
    if surface and altitude != 0.0:
        raise PlanError(f"route of {name}: a boat has altitude 0")
    if not surface and altitude <= 0.0:
        raise PlanError(f"route of {name}: the altitude must be positive")
    return Route(tuple(to_degrees(mission, p) for p in points), altitude)


def _rows(name: str, item: Any, width: int) -> tuple[Row, ...]:
    try:
        rows = tuple(tuple(float(x) for x in row) for row in item)
    except (TypeError, ValueError) as exc:
        raise PlanError(f"{name}: {exc!r}") from exc
    if len(rows) < MIN_POINTS or any(len(row) != width for row in rows):
        raise PlanError(
            f"{name}: at least {MIN_POINTS} rows of {width} numbers"
        )
    if not all(math.isfinite(x) for row in rows for x in row):
        raise PlanError(f"{name}: numbers must be finite")
    if any(b[0] <= a[0] for a, b in itertools.pairwise(rows)):
        raise PlanError(f"{name}: the times must increase")
    return rows


def _parse_track(name: str, item: Any, mission: MissionSpec) -> TimedTrack:
    if not isinstance(item, Mapping):
        raise PlanError(f"track of {name}: must be a table")
    rows = _rows(f"track of {name}", item.get("rows"), 4)
    declared = mission.vehicles[name].limits.signals
    signals = item.get("signals", {})
    if set(signals) != set(declared):
        raise PlanError(
            f"track of {name}: signals {sorted(signals)}, but the mission "
            f"declares {sorted(declared)}"
        )
    surface = mission.vehicles[name].domain == SURFACE
    if surface and any(row[3] != 0.0 for row in rows):
        raise PlanError(f"track of {name}: a boat has altitude 0")
    if not surface and any(row[3] <= 0.0 for row in rows):
        raise PlanError(f"track of {name}: the altitude must be positive")
    return TimedTrack(
        rows,
        (mission.frame.lat_deg, mission.frame.lon_deg),
        {k: _rows(f"{k} of {name}", v, 2) for k, v in signals.items()},
    )


def load_routes(
    path: str | Path, mission: MissionSpec
) -> dict[str, Route | TimedTrack]:
    """Read the routes of a mission from a file."""
    try:
        data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise PlanError(f"cannot read {path}: {exc}") from exc
    return parse_routes(data, mission)
