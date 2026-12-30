"""The place of a mission: land around water, with an island in the middle.

A circular place has three circles with the same centre. An irregular one
has the same three sizes, but each shore moves in and out by smooth waves.
Angles are in radians, counter-clockwise from east; distances in metres
from the centre.
"""

from __future__ import annotations

import itertools
import math
from dataclasses import dataclass

from experiments.x1.draw import Draw
from mission_dt.mission.geometry import Point
from mission_dt.sitl.environment import LAND, WATER, Area

CIRCULAR = "circular"
IRREGULAR = "irregular"
FORMS = (CIRCULAR, IRREGULAR)

LAND_M = (300.0, 400.0)
WATER_M = (140.0, 200.0)
ISLAND_M = (35.0, 60.0)
"""Ranges of the three radii (decision D206)."""

WATER_BAND_M = 100.0
LAND_BAND_M = 110.0
"""Narrowest water and land of a circular place, from shore to shore."""

IRREGULAR_BANDS_M = (95.0, 100.0)
"""The same for an irregular place, in every direction: water, land."""

WAVES = (2, 3, 4, 5)
AMPLITUDE = (0.10, 0.22)
"""Largest change of a radius, as a share of it. It is made smaller when
a band would be too narrow."""

STEP_DEG = 5


def polar(radius: float, angle: float) -> Point:
    """Point at a distance and an angle from the centre."""
    return radius * math.cos(angle), radius * math.sin(angle)


@dataclass(frozen=True)
class Shore:
    """A closed line around the centre: a circle with waves."""

    radius_m: float
    waves: tuple[tuple[int, float, float], ...] = ()

    def at(self, angle: float) -> float:
        """Distance from the centre to the shore in one direction."""
        change = sum(a * math.cos(k * angle + p) for k, a, p in self.waves)
        return self.radius_m * (1.0 + change)

    def scaled(self, share: float) -> Shore:
        """Return the same shore with smaller waves."""
        waves = tuple((k, a * share, p) for k, a, p in self.waves)
        return Shore(self.radius_m, waves)

    def line(self, step_deg: int = STEP_DEG) -> tuple[Point, ...]:
        """Vertices of the shore, one every few degrees."""
        angles = (math.radians(d) for d in range(0, 360, step_deg))
        return tuple(polar(self.at(a), a) for a in angles)


@dataclass(frozen=True)
class Shape:
    """Land, water and island of one place."""

    form: str
    land: Shore
    water: Shore
    island: Shore

    def bands(self) -> tuple[float, float]:
        """Narrowest water and narrowest land, in any direction."""
        angles = [math.radians(d) for d in range(0, 360, 2)]
        return (
            min(self.water.at(a) - self.island.at(a) for a in angles),
            min(self.land.at(a) - self.water.at(a) for a in angles),
        )

    def areas(self) -> tuple[Area, ...]:
        """Areas from the top one down, for the environment."""
        return (
            Area("island", LAND, self.island.line()),
            Area("water", WATER, self.water.line()),
            Area("land", LAND, self.land.line()),
        )

    def describe(self) -> dict[str, object]:
        """Every measure of the place, to be kept with the flight."""
        shores = {
            "land": self.land,
            "water": self.water,
            "island": self.island,
        }
        water, land = self.bands()
        return {
            "form": self.form,
            "narrowest_water_m": round(water, 1),
            "narrowest_land_m": round(land, 1),
            **{
                name: {
                    "radius_m": round(shore.radius_m, 2),
                    "smallest_radius_m": round(
                        min(math.hypot(*p) for p in shore.line()), 2
                    ),
                    "largest_radius_m": round(
                        max(math.hypot(*p) for p in shore.line()), 2
                    ),
                    "inside_m2": round(_inside_m2(shore.line())),
                    "waves": [
                        {"number": k, "share": a, "phase_rad": p}
                        for k, a, p in shore.waves
                    ],
                }
                for name, shore in shores.items()
            },
        }


def _inside_m2(line: tuple[Point, ...]) -> float:
    pairs = itertools.pairwise((*line, line[0]))
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in pairs)) / 2


def _wavy(radius: float, draw: Draw) -> Shore:
    waves = [
        (k, draw.between(-1.0, 1.0) / k, draw.between(0.0, 2.0 * math.pi))
        for k in WAVES
    ]
    shore = Shore(1.0, tuple(waves))
    largest = max(
        abs(shore.at(math.radians(d)) - 1.0) for d in range(0, 360, 2)
    )
    share = draw.between(*AMPLITUDE) / largest
    return Shore(radius, tuple((k, a * share, p) for k, a, p in waves))


def shape(form: str, seed: int) -> Shape:
    """Draw a place; both forms of a pair have the same three radii."""
    draw = Draw(seed)
    island = draw.between(*ISLAND_M)
    water = draw.between(max(WATER_M[0], island + WATER_BAND_M), WATER_M[1])
    land = draw.between(max(LAND_M[0], water + LAND_BAND_M), LAND_M[1])
    if form == CIRCULAR:
        return Shape(form, Shore(land), Shore(water), Shore(island))
    shores = [_wavy(r, draw) for r in (land, water, island)]
    share = 1.0
    while True:
        place = Shape(form, *(s.scaled(share) for s in shores))
        if all(
            b >= least
            for b, least in zip(place.bands(), IRREGULAR_BANDS_M, strict=True)
        ):
            return place
        share *= 0.95
