"""Routes of the vehicles of a mission, read from a TOML file.

A route is a closed list of points, in metres east and north of the
mission's origin, at one altitude. The vehicle starts at the first point
and repeats the route until the mission ends. ``configs/flights/`` holds
examples.
"""

from __future__ import annotations

import math
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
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


def to_degrees(mission: MissionSpec, point: Point) -> Point:
    """Latitude and longitude of a point given in metres."""
    east, north = point
    frame = mission.frame
    scale = M_PER_DEG * math.cos(math.radians(frame.lat_deg))
    return (frame.lat_deg + north / M_PER_DEG, frame.lon_deg + east / scale)


def parse_routes(
    data: Mapping[str, Any], mission: MissionSpec
) -> dict[str, Route]:
    """Check the ``[routes]`` table and return one route per vehicle."""
    table = data.get("routes")
    if not isinstance(table, Mapping):
        raise PlanError("the file has no [routes] table")
    missing = [v for v in mission.vehicles if v not in table]
    unknown = [v for v in table if v not in mission.vehicles]
    if missing or unknown:
        raise PlanError(
            f"vehicles without a route: {missing}; unknown vehicles: {unknown}"
        )
    return {
        name: _parse_route(name, table[name], mission)
        for name in mission.vehicles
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


def load_routes(path: str | Path, mission: MissionSpec) -> dict[str, Route]:
    """Read the routes of a mission from a file."""
    try:
        data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise PlanError(f"cannot read {path}: {exc}") from exc
    return parse_routes(data, mission)
