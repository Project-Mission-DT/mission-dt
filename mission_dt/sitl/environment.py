"""Wind and current that change with the place and with the time.

An environment has areas, such as land over water, each one with its own
mean wind, and gusts that pass over all of them. The program that flies a
vehicle asks for the conditions at its true position and gives them to its
simulator while it flies.

The simulated boat of ArduPilot does not feel the wind. The wind that
pushes it is therefore added to the current, as a share of the speed of the
wind: search and rescue calls this the leeway of a drifting object.

Directions are those from which the wind and the current come, in degrees
clockwise from north, as ArduPilot uses them.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from functools import cached_property
from typing import Any

from ..mission.geometry import Point, Region

LAND = "land"
WATER = "water"
SURFACES = (LAND, WATER)
STEP = 0.1
"""Changes of the wind smaller than this, in m/s, are not sent."""

CURRENT_STEP = 0.02
TURN_DEG = 2.0


@dataclass(frozen=True)
class Area:
    """One area: a polygon and what is below the vehicles in it."""

    name: str
    surface: str
    vertices: tuple[Point, ...]

    def __post_init__(self) -> None:
        if self.surface not in SURFACES:
            raise ValueError(f"area {self.name}: unknown {self.surface}")
        Region(self.name, self.vertices)  # checks the polygon


@dataclass(frozen=True)
class Gust:
    """A gust: it rises, stays and falls, with smooth changes."""

    start_s: float
    rise_s: float
    hold_s: float
    fall_s: float
    peak_mps: float

    def share(self, t: float) -> float:
        """How much of the gust is there at time ``t``, from 0 to 1."""
        t -= self.start_s
        if t <= 0.0:
            return 0.0
        if t < self.rise_s:
            return 0.5 - 0.5 * math.cos(math.pi * t / self.rise_s)
        t -= self.rise_s + self.hold_s
        if t <= 0.0:
            return 1.0
        if t < self.fall_s:
            return 0.5 + 0.5 * math.cos(math.pi * t / self.fall_s)
        return 0.0


@dataclass(frozen=True)
class Conditions:
    """What acts on a vehicle at one instant."""

    surface: str
    wind_mps: float
    wind_from_deg: float
    current_mps: float
    current_from_deg: float

    def differs(self, other: Conditions | None) -> bool:
        """Tell whether the simulator must be told."""
        return (
            other is None
            or self.surface != other.surface
            or abs(self.wind_mps - other.wind_mps) >= STEP
            or abs(self.current_mps - other.current_mps) >= CURRENT_STEP
            or _turn(self.current_from_deg, other.current_from_deg) >= TURN_DEG
            or _turn(self.wind_from_deg, other.wind_from_deg) >= TURN_DEG
        )


def _turn(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


def vector(speed: float, from_deg: float) -> Point:
    """Velocity east and north of what comes from a direction."""
    angle = math.radians(from_deg)
    return -speed * math.sin(angle), -speed * math.cos(angle)


@dataclass(frozen=True)
class Environment:
    """The environment of one flight.

    The first area of ``areas`` that holds a place decides, so an island
    comes before the water around it. Outside every area it is land.
    ``mean_mps`` gives the mean wind over each surface; ``leeway`` is the
    share of the wind that pushes a boat.
    """

    areas: tuple[Area, ...]
    mean_mps: Mapping[str, float]
    wind_from_deg: float
    gusts: tuple[Gust, ...] = ()
    turbulence: float = 0.0
    current_mps: float = 0.0
    current_from_deg: float = 0.0
    leeway: float = 0.0

    def __post_init__(self) -> None:
        if set(self.mean_mps) != set(SURFACES):
            raise ValueError(f"the mean wind must be given for {SURFACES}")
        numbers = (*self.mean_mps.values(), self.current_mps, self.leeway)
        if not all(math.isfinite(x) and x >= 0.0 for x in numbers):
            raise ValueError("speeds and leeway must be zero or more")

    @cached_property
    def _regions(self) -> tuple[tuple[str, Region], ...]:
        return tuple(
            (a.surface, Region(a.name, a.vertices)) for a in self.areas
        )

    def surface(self, point: Point) -> str:
        """Tell what is below a place."""
        inside = (s for s, r in self._regions if r.margin(point) >= 0.0)
        return next(inside, LAND)

    def wind_mps(self, t: float, surface: str) -> float:
        """Speed of the wind over a surface, with the gusts."""
        mean = self.mean_mps[surface]
        extra = (g.share(t) * (g.peak_mps - mean) for g in self.gusts)
        return mean + max(0.0, *extra, 0.0)

    def at(self, t: float, point: Point) -> Conditions:
        """Conditions at a place, ``t`` seconds after the start."""
        surface = self.surface(point)
        wind = self.wind_mps(max(0.0, t), surface)
        east, north = self.water_velocity(wind)
        speed = math.hypot(east, north)
        came_from = math.degrees(math.atan2(-east, -north)) % 360.0
        return Conditions(
            surface,
            round(wind, 2),
            self.wind_from_deg,
            round(speed, 3),
            round(came_from, 1) if speed > 0.0 else 0.0,
        )

    def water_velocity(self, wind_mps: float) -> Point:
        """Velocity given to a boat by the current and by a wind."""
        ce, cn = vector(self.current_mps, self.current_from_deg)
        we, wn = vector(self.leeway * wind_mps, self.wind_from_deg)
        return ce + we, cn + wn

    @property
    def strongest_mps(self) -> float:
        """Strongest wind of the flight, over any surface."""
        peaks = (g.peak_mps for g in self.gusts)
        return max(*self.mean_mps.values(), *peaks)

    def to_json(self) -> str:
        """Environment as JSON text."""
        return json.dumps(asdict(self), allow_nan=False)

    @staticmethod
    def from_data(data: Mapping[str, Any]) -> Environment:
        """Read an environment from JSON data."""
        rest = dict(data)
        areas = tuple(
            Area(a["name"], a["surface"], _points(a["vertices"]))
            for a in rest.pop("areas")
        )
        gusts = tuple(Gust(**g) for g in rest.pop("gusts", ()))
        return Environment(areas=areas, gusts=gusts, **rest)


def _points(items: Sequence[Sequence[float]]) -> tuple[Point, ...]:
    return tuple((float(x), float(y)) for x, y in items)


def parameters(
    now: Conditions, before: Conditions | None, surface_vehicle: bool
) -> list[tuple[str, float]]:
    """Parameters of ArduPilot that make a simulator follow the change."""
    if surface_vehicle:
        wanted = _tide(now)
        old = _tide(before) if before else {}
    else:
        wanted, old = _wind(now), _wind(before) if before else {}
    return [(k, v) for k, v in wanted.items() if old.get(k) != v]


def _tide(c: Conditions) -> dict[str, float]:
    return {
        "SIM_TIDE_DIR": c.current_from_deg,
        "SIM_TIDE_SPEED": c.current_mps,
    }


def _wind(c: Conditions) -> dict[str, float]:
    return {"SIM_WIND_DIR": c.wind_from_deg, "SIM_WIND_SPD": c.wind_mps}
