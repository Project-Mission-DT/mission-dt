"""What the confidence learns from calibration flights (ADR 0013).

Two things are learned, both from flights that are never used to evaluate:

- the deviations of the vehicles from their course, by class and by the
  age of the last report (:func:`deviations_from`);
- a correction of the number, one for each kind of objective, from what
  was said and what happened (:func:`fit`).

To learn the correction, each flight is judged with the deviations of the
other flights only.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from ..mission.motion import Track
from ..mission.objectives import ALTITUDE
from ..mission.spec import MissionSpec
from .confidence import (
    AGES,
    STEP_S,
    Course,
    Deviation,
    Deviations,
    Row,
    heading_of,
    straight_on,
)
from .sets import Report

FORMAT = 1
CLIP = 1e-4


# ---------------------------------------------------------- deviations
def deviations_from(
    mission: MissionSpec,
    tracks: Mapping[str, Track],
    reports: Mapping[str, Sequence[Report]],
    instants: Sequence[float],
    flight: str,
    course: Course = straight_on,
) -> Deviations:
    """Measure one flight: a row for each group and each instant.

    ``tracks`` is the true motion and ``reports`` every message sent, in
    order. The group with number ``i`` uses the instants ``i``, ``i + n``
    and so on, where ``n`` is the number of groups, so that no instant
    counts twice.
    """
    signals = {
        v.vehicle_class: tuple(sorted(v.limits.signals))
        for v in mission.vehicles.values()
    }
    groups = [g.vehicles for g in mission.groups.values()] or [
        tuple(mission.vehicles)
    ]
    rows = []
    for i, instant in enumerate(instants):
        row: dict[str, list[list[Deviation]]] = {}
        for vehicle in groups[i % len(groups)]:
            report = _last(reports[vehicle], instant)
            if report is None:
                raise ValueError(f"{vehicle} sent nothing by {instant:.1f} s")
            name = mission.vehicles[vehicle].vehicle_class
            row.setdefault(name, []).append(
                _path(tracks[vehicle], report, vehicle, signals[name], course)
            )
        rows.append(row)
    return Deviations(signals, tuple(rows), (flight,) * len(rows))


def _last(reports: Sequence[Report], t: float) -> Report | None:
    low, high = 0, len(reports)
    while low < high:
        middle = (low + high) // 2
        if reports[middle].tau <= t:
            low = middle + 1
        else:
            high = middle
    return reports[low - 1] if low else None


def _path(
    track: Track,
    report: Report,
    vehicle: str,
    signals: Sequence[str],
    course: Course,
) -> list[Deviation]:
    e, n = heading_of(report)
    path = []
    for k in range(AGES):
        t = report.tau + k * STEP_S
        x, y, z = track.at(t)
        east, north, altitude = course(vehicle, report, t)
        dx, dy = x - east, y - north
        path.append(
            (
                dx * e + dy * n,
                dx * n - dy * e,
                z - altitude,
                *(track.value(s, t) - report.signals[s] for s in signals),
            )
        )
    return path


def joined(parts: Iterable[Deviations]) -> Deviations:
    """Put the deviations of several flights together."""
    signals: Mapping[str, tuple[str, ...]] = {}
    rows: list[Row] = []
    flights: list[str] = []
    for part in parts:
        if signals and part.signals != signals:
            raise ValueError("the flights do not have the same signals")
        signals = part.signals
        rows += part.rows
        flights += part.flights
    return Deviations(signals, tuple(rows), tuple(flights))


# ---------------------------------------------------------- correction
@dataclass(frozen=True)
class Reading:
    """A confidence that was given, and whether the objective was met.

    ``times`` says how many equal readings of the flight it stands for.
    """

    flight: str
    said: float
    met: bool
    times: float = 1.0


@dataclass(frozen=True)
class Logistic:
    """Correction of a confidence: a line on the scale of the log odds.

    With slope 1 and offset 0 it changes nothing. A slope below 1 brings
    a number that was too sure closer to the middle.
    """

    slope: float = 1.0
    offset: float = 0.0

    def __call__(self, said: float) -> float:
        """Return the corrected confidence."""
        return _chance(self.slope * _log_odds(said) + self.offset)


def _chance(x: float) -> float:
    if x >= 0:
        return 1 / (1 + math.exp(-x))
    return math.exp(x) / (1 + math.exp(x))


def _log_odds(p: float) -> float:
    p = min(max(p, CLIP), 1 - CLIP)
    return math.log(p / (1 - p))


def by_flight(
    readings: Iterable[Reading],
) -> list[tuple[Reading, float]]:
    """Give every flight the same total weight, whatever its readings.

    Consecutive readings of one flight resemble one another, so a long
    unknown stretch must not count as many cases (decision D85).
    """
    kept = list(readings)
    count: dict[str, float] = {}
    for reading in kept:
        count[reading.flight] = count.get(reading.flight, 0) + reading.times
    return [(r, r.times / count[r.flight]) for r in kept]


def fit(readings: Iterable[Reading], prior: float = 1.0) -> Logistic:
    """Learn the correction that makes the readings most likely.

    ``prior`` counts like that many flights in favour of no correction,
    so with few flights, or with flights that all say the same, the number
    changes little. Newton's method; the function has one maximum.
    """
    cases = [
        (_log_odds(r.said), float(r.met), w) for r, w in by_flight(readings)
    ]
    slope, offset = 1.0, 0.0

    def loss(a: float, b: float) -> float:
        total = prior * ((a - 1) ** 2 + b**2) / 2
        for x, y, w in cases:
            z = a * x + b
            softplus = max(z, 0.0) + math.log1p(math.exp(-abs(z)))
            total += w * (softplus - y * z)
        return total

    best = loss(slope, offset)
    for _ in range(100):
        ga, gb = prior * (slope - 1), prior * offset
        haa, hab, hbb = prior, 0.0, prior
        for x, y, w in cases:
            p = _chance(slope * x + offset)
            error, spread = w * (p - y), w * p * (1 - p)
            ga, gb = ga + error * x, gb + error
            haa += spread * x * x
            hab += spread * x
            hbb += spread
        size = haa * hbb - hab * hab
        da, db = (hbb * ga - hab * gb) / size, (haa * gb - hab * ga) / size
        step = 1.0
        while step > 1e-6:
            new = loss(slope - step * da, offset - step * db)
            if new <= best:
                break
            step /= 2
        else:
            break
        slope, offset = slope - step * da, offset - step * db
        if best - new < 1e-12:
            break
        best = new
    return Logistic(slope, offset)


def share_met(readings: Iterable[Reading]) -> float:
    """Mean over flights of the share of readings that were met."""
    weighted = by_flight(readings)
    total = math.fsum(w for _, w in weighted)
    if not total:
        raise ValueError("no reading")
    return math.fsum(w for r, w in weighted if r.met) / total


# -------------------------------------------------------------- content
def to_content(deviations: Deviations) -> dict[str, Any]:
    """Return the content of a JSON file, with three decimals."""
    return {
        "format": FORMAT,
        "step_s": STEP_S,
        "ages": AGES,
        "quantities": ["ahead", "right", ALTITUDE],
        "signals": {k: list(v) for k, v in deviations.signals.items()},
        "flights": list(deviations.flights),
        "rows": [
            {
                name: [
                    [[round(x, 3) for x in deviation] for deviation in path]
                    for path in paths
                ]
                for name, paths in row.items()
            }
            for row in deviations.rows
        ],
    }


def from_content(content: Mapping[str, Any]) -> Deviations:
    """Read what :func:`to_content` wrote."""
    expected = (FORMAT, STEP_S, AGES)
    found = (content["format"], content["step_s"], content["ages"])
    if found != expected:
        raise ValueError(f"deviations of another format: {found}")
    return Deviations(
        {k: tuple(v) for k, v in content["signals"].items()},
        tuple(
            {
                name: [[tuple(d) for d in path] for path in paths]
                for name, paths in row.items()
            }
            for row in content["rows"]
        ),
        tuple(content["flights"]),
    )
