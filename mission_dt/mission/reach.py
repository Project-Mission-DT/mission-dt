"""Check that the vehicles can do what the plan asks, in the wind expected.

The check is made before the mission (decisions D202 and D208). For each
moment of a planned track it compares the speed that the vehicle must have
through the air, or through the water, with the one that it can keep. A
wind of 6 m/s against a vehicle that must advance at 5 m/s asks for 11 m/s
through the air.

There are three answers:

- **feasible**: the vehicle keeps up even in the strongest gust expected;
- **infeasible as planned**: it cannot keep up in the mean wind, for longer
  than a short delay that it can make up for;
- **depends**: only in the gusts it may fall behind.

The answer names the vehicle, the stretch and the objectives concerned.
It is not a verdict: it speaks of the plan, not of what happened.

A mission is also refused when it lasts longer than the battery allows,
with a reserve that is never below 20%.
"""

from __future__ import annotations

import itertools
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

from .geometry import Point
from .objectives import vehicles_of
from .spec import MissionSpec

FEASIBLE = "feasible"
DEPENDS = "depends"
INFEASIBLE = "infeasible as planned"
ANSWERS = (FEASIBLE, DEPENDS, INFEASIBLE)

DELAY_S = 3.0
"""A shorter stretch above the capability is only a small delay."""

RESERVE_MIN = 0.2
"""Smallest share of the battery that must be left at the end."""

Row = tuple[float, float, float, float]
Medium = Callable[[float, Point], tuple[Point, Point]]
"""Velocity of the air or of the water at a time and a place: the mean one
and the one with the strongest gust."""


@dataclass(frozen=True)
class Reach:
    """Answer for one vehicle.

    ``mean_load`` and ``gust_load`` are the largest shares of its
    capability that the plan asks for, over a stretch of ``DELAY_S``.
    ``start_s`` and ``end_s`` limit the worst stretch.
    """

    vehicle: str
    answer: str
    mean_load: float
    gust_load: float
    start_s: float
    end_s: float
    objectives: tuple[str, ...] = ()

    def __str__(self) -> str:
        where = f"{self.start_s:.0f} to {self.end_s:.0f} s"
        return (
            f"{self.vehicle}: {self.answer}; the plan asks for "
            f"{self.mean_load:.0%} of its speed in the mean wind and "
            f"{self.gust_load:.0%} in the gusts, at {where}; objectives: "
            f"{', '.join(self.objectives) or 'none'}"
        )


def _sustained(loads: Sequence[tuple[float, float]]) -> tuple[float, float]:
    """Largest load kept for ``DELAY_S``, and when that stretch starts.

    ``loads`` holds pairs of time and load; the load kept over a stretch is
    the smallest one in it.
    """
    best, when = 0.0, loads[0][0]
    for i, (t, _) in enumerate(loads):
        kept = math.inf
        for u, load in loads[i:]:
            kept = min(kept, load)
            if u - t >= DELAY_S:
                if kept > best:
                    best, when = kept, t
                break
            if kept <= best:
                break
    return best, when


def reach(
    vehicle: str, rows: Sequence[Row], capability_mps: float, medium: Medium
) -> Reach:
    """Check one track: rows of time, east, north and altitude."""
    mean: list[tuple[float, float]] = []
    gusts: list[tuple[float, float]] = []
    for a, b in itertools.pairwise(rows):
        span = b[0] - a[0]
        east, north = (b[1] - a[1]) / span, (b[2] - a[2]) / span
        still, strong = medium(a[0], (a[1], a[2]))
        for loads, (u, v) in ((mean, still), (gusts, strong)):
            speed = math.hypot(east - u, north - v)
            loads.append((a[0], speed / capability_mps))
    mean_load, mean_at = _sustained(mean)
    gust_load, gust_at = _sustained(gusts)
    if mean_load > 1.0:
        answer, start = INFEASIBLE, mean_at
    elif gust_load > 1.0:
        answer, start = DEPENDS, gust_at
    else:
        answer, start = FEASIBLE, gust_at
    return Reach(
        *(vehicle, answer, round(mean_load, 4), round(gust_load, 4)),
        *(start, start + DELAY_S),
    )


def check_tracks(
    mission: MissionSpec,
    tracks: Mapping[str, Sequence[Row]],
    capability_mps: Mapping[str, float],
    medium: Mapping[str, Medium],
) -> dict[str, Reach]:
    """Check every vehicle; capability and medium are given by domain."""
    result = {}
    for name, rows in tracks.items():
        domain = mission.vehicles[name].domain
        found = reach(name, rows, capability_mps[domain], medium[domain])
        concerned = tuple(
            o.id
            for o in mission.objectives.values()
            if name in vehicles_of(o.formula)
        )
        result[name] = Reach(
            *(name, found.answer, found.mean_load, found.gust_load),
            *(found.start_s, found.end_s, concerned),
        )
    return result


def worst(answers: Mapping[str, Reach]) -> str:
    """Answer of the mission: that of its worst vehicle."""
    return max((r.answer for r in answers.values()), key=ANSWERS.index)


def battery_allows(
    duration_s: float, endurance_s: float, reserve: float = RESERVE_MIN
) -> bool:
    """Tell whether the battery lasts for the mission and its reserve.

    ``endurance_s`` is how long the vehicle works with a full battery. It
    should be measured on the vehicle, with its load: makers often give the
    time without one.
    """
    if not RESERVE_MIN <= reserve < 1.0:
        raise ValueError(
            f"the reserve must be {RESERVE_MIN:.0%} or more, and below 100%"
        )
    if endurance_s <= 0.0:
        raise ValueError("the endurance must be positive")
    return duration_s <= endurance_s * (1.0 - reserve)
