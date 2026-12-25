"""The declared mission: vehicles, limits, groups, objectives (ADR 0008).

These classes hold a mission that was already checked by
:mod:`mission_dt.mission.parse`. They change nothing in the mission core:
the monitor of package P5 reads them.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, field

from .geometry import LocalFrame, Place
from .objectives import ALTITUDE, Timed

MISSION = "mission"
GROUP = "group"
VEHICLE = "vehicle"
SCOPES = (MISSION, GROUP, VEHICLE)


@dataclass(frozen=True)
class SignalLimits:
    """Declared limits of one signal, such as the battery voltage."""

    error: float
    rate_per_s: float


@dataclass(frozen=True)
class Limits:
    """What the operator declares about the motion and sensors of a vehicle.

    They are limits with slack, not typical values: the verdicts are
    guaranteed only while the vehicle respects them. The horizontal rate
    is the largest own speed plus the largest drift by wind or current.
    ``velocity_error_mps`` and ``acceleration_mps2`` come together and
    describe vehicles that report their velocity.
    """

    position_error_m: float
    speed_mps: float
    drift_mps: float
    altitude_error_m: float = 0.0
    vertical_rate_mps: float = 0.0
    velocity_error_mps: float | None = None
    acceleration_mps2: float | None = None
    clock_error_s: float = 0.0
    signals: Mapping[str, SignalLimits] = field(default_factory=dict)

    @property
    def horizontal_rate_mps(self) -> float:
        """Largest horizontal rate of change of the position."""
        return self.speed_mps + self.drift_mps

    def horizontal_radius(self, age_s: float) -> float:
        """Radius that holds the vehicle when its report is ``age_s`` old.

        The smaller of the rate set and, when declared, the velocity set.
        """
        rate = self.position_error_m + self.horizontal_rate_mps * (
            age_s + self.clock_error_s
        )
        if self.velocity_error_mps is None or self.acceleration_mps2 is None:
            return rate
        span = age_s + self.clock_error_s
        velocity = (
            self.position_error_m
            + self.velocity_error_mps * age_s
            + self.horizontal_rate_mps * self.clock_error_s
            + 0.5 * self.acceleration_mps2 * span * span
        )
        return min(rate, velocity)

    def radius(self, quantity: str, age_s: float) -> float:
        """Half-width of the interval of the altitude or of a signal."""
        if quantity == ALTITUDE:
            error, rate = self.altitude_error_m, self.vertical_rate_mps
        else:
            signal = self.signals[quantity]
            error, rate = signal.error, signal.rate_per_s
        return error + rate * (age_s + self.clock_error_s)

    def cylinder_radius(self, age_s: float) -> float:
        """Largest distance from the center to a point of the cylinder."""
        return math.hypot(
            self.horizontal_radius(age_s), self.radius(ALTITUDE, age_s)
        )


@dataclass(frozen=True)
class Vehicle:
    """One vehicle of the mission."""

    id: str
    vehicle_class: str
    domain: str
    limits: Limits


@dataclass(frozen=True)
class Group:
    """Vehicles that act together; the leader is optional."""

    id: str
    vehicles: tuple[str, ...]
    leader: str | None = None


@dataclass(frozen=True)
class Objective:
    """One objective, with its place in the priorities.

    ``level`` counts from 1, the highest. ``weight`` compares objectives
    of the same level and adds up to 1 in it. ``tied_with_next`` marks a
    neighbour declared equal, which the comparison of versions needs.
    """

    id: str
    kind: str
    scope: str
    target: str
    formula: Timed
    level: int
    rank: int
    weight: float
    tied_with_next: bool = False
    description: str = ""


@dataclass(frozen=True)
class Level:
    """One priority level; its objectives are in the operator's ranking."""

    number: int
    name: str
    objectives: tuple[str, ...]


@dataclass(frozen=True)
class MissionSpec:
    """A checked mission declaration.

    ``digest`` identifies the content of the file, without comments and
    layout, so that a record can say which declaration it followed.
    """

    id: str
    description: str
    duration_s: float
    frame: LocalFrame
    telemetry_period_s: float
    vehicles: Mapping[str, Vehicle]
    groups: Mapping[str, Group]
    regions: Mapping[str, Place]
    levels: tuple[Level, ...]
    objectives: Mapping[str, Objective]
    digest: str

    def in_level(self, number: int) -> tuple[Objective, ...]:
        """Objectives of a level, most important first."""
        level = self.levels[number - 1]
        return tuple(self.objectives[name] for name in level.objectives)
