"""Wind, gusts and current of a flight of X1b.

The mean wind of an hour and its strongest gust come together, from the
hourly records of INMET at Belém Novo, Porto Alegre (``wind.csv``: 27,961
hours, December 2022 to November 2026). A flight lasts five minutes, so
its mean wind does not change; the gusts come and go.
"""

from __future__ import annotations

import csv
import functools
from dataclasses import dataclass
from pathlib import Path

from experiments.x1.draw import Draw
from mission_dt.sitl.environment import LAND, WATER, Gust

MORNING, AFTERNOON, NIGHT = "morning", "afternoon", "night"
PERIODS = (MORNING, AFTERNOON, NIGHT)
"""Local time: 7 to 11 h, 12 to 18 h, and 19 to 6 h."""

OVER_WATER = {MORNING: 1.1, AFTERNOON: 1.2, NIGHT: 1.45}
"""Mean wind over water divided by the one over land (decision D201)."""

GUST_LIMIT_MPS = 10.0
"""Hours with a stronger gust are left out: nobody would fly."""

CURRENT_MPS = (0.0, 0.5)
LEEWAY = (0.03, 0.05)
"""Share of the wind that pushes a boat (decision D207)."""

TURBULENCE = (0.0, 0.3)
RISE_S, HOLD_S, FALL_S = (1.5, 3.0), (3.0, 8.0), (2.0, 4.0)
PAUSE_S = (10.0, 40.0)
SHARE = (0.4, 1.0)
"""Shape of the gusts, and how much of the strongest one each one has."""

DURATION_S = 300.0


@dataclass(frozen=True)
class Weather:
    """What is drawn for a flight, before it is put on a place."""

    period: str
    mean_mps: float
    gust_mps: float
    wind_from_deg: float
    gusts: tuple[Gust, ...]
    turbulence: float
    current_mps: float
    current_from_deg: float
    leeway: float

    def means(self, over_water: float) -> dict[str, float]:
        """Mean wind over each surface."""
        return {
            LAND: self.mean_mps,
            WATER: round(self.mean_mps * over_water, 2),
        }


@functools.cache
def hours(period: str) -> tuple[tuple[float, float, int], ...]:
    """Mean wind, strongest gust and number of hours, for one period."""
    path = Path(__file__).with_name("wind.csv")
    with path.open(encoding="ascii", newline="") as file:
        return tuple(
            (float(r["mean_mps"]), float(r["gust_mps"]), int(r["hours"]))
            for r in csv.DictReader(file)
            if r["period"] == period
        )


def _hour(period: str, draw: Draw) -> tuple[float, float]:
    rows = hours(period)
    place = draw.between(0.0, sum(count for *_, count in rows))
    for mean, gust, count in rows:
        place -= count
        if place < 0:
            return mean, gust
    return rows[-1][:2]


def _gusts(mean: float, strongest: float, draw: Draw) -> tuple[Gust, ...]:
    times, t = [], draw.between(0.0, PAUSE_S[1])
    while t < DURATION_S:
        spans = [round(draw.between(*r), 2) for r in (RISE_S, HOLD_S, FALL_S)]
        times.append((round(t, 2), *spans))
        t += sum(spans) + draw.between(*PAUSE_S)
    first = draw.one_of(range(len(times)))
    return tuple(
        Gust(
            *time,
            round(
                mean
                + (strongest - mean)
                * (1.0 if i == first else draw.between(*SHARE)),
                2,
            ),
        )
        for i, time in enumerate(times)
    )


def weather(period: str, draw: Draw) -> tuple[Weather, int]:
    """Draw the weather; also tells how many hours were too windy."""
    refused = 0
    while True:
        mean, gust = _hour(period, draw)
        if gust <= GUST_LIMIT_MPS:
            break
        refused += 1
    return (
        Weather(
            period=period,
            mean_mps=mean,
            gust_mps=gust,
            wind_from_deg=round(draw.between(0.0, 359.9), 1),
            gusts=_gusts(mean, gust, draw),
            turbulence=round(draw.between(*TURBULENCE), 2),
            current_mps=round(draw.between(*CURRENT_MPS), 2),
            current_from_deg=round(draw.between(0.0, 359.9), 1),
            leeway=round(draw.between(*LEEWAY), 4),
        ),
        refused,
    )
