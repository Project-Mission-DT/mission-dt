"""How good the confidence of the twin is, over the flights of X1.

The flight is the unit: the errors are first averaged inside a flight and
then over flights. Each type of objective counts the same, because in some
types almost every case is met and a general average would hide the
difficult ones (decision D194).
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Iterable, Mapping, Sequence
from random import Random
from typing import Any

from mission_dt.bench.stats import bootstrap_ci
from mission_dt.monitor.methods import TWIN

from .chances import (
    ANNOUNCED,
    BINS,
    CORRECTED,
    MAIN,
    NOW,
    READINGS,
    RECEIVER,
    SO_FAR,
    WAYS,
    sensor_of,
)
from .compare import CONFIDENCE, SEED, holm, sign_flip, table

Judged = Mapping[str, Any]
Total = dict[str, Any]
Totals = dict[str, dict[str, Total]]
"""Sums of one flight, by type of objective and by way."""

RESAMPLES = 1000
LIMIT = 0.05
"""Largest calibration error that the plan accepts."""


def totals_of(
    flight: Judged, reading: str, conditions: Iterable[str]
) -> Totals:
    """Add up one flight over several conditions."""
    wanted, found = set(conditions), Totals()
    for run in flight["runs"]:
        if run["method"] != TWIN or run["condition"] not in wanted:
            continue
        for kind, ways in (
            (run.get("confidence") or {}).get(reading, {}).items()
        ):
            for way, total in ways.items():
                _add(found.setdefault(kind, {}), way, total)
    return found


def _add(ways: dict[str, Total], way: str, total: Total) -> None:
    kept = ways.get(way)
    if kept is None:
        ways[way] = {
            **total,
            "paired": list(total["paired"]),
            "bins": [list(b) for b in total["bins"]],
        }
        return
    for key in ("cases", "silent", "met", "error"):
        kept[key] += total[key]
    for i, value in enumerate(total["paired"]):
        kept["paired"][i] += value
    for mine, other in zip(kept["bins"], total["bins"], strict=True):
        for i, value in enumerate(other):
            mine[i] += value


def _error(total: Total) -> float | None:
    return total["error"] / total["cases"] if total["cases"] else None


def _means(flights: Sequence[Totals], way: str) -> dict[str, float]:
    """Mean error of a way over the flights, by type of objective."""
    values: dict[str, list[float]] = {}
    for flight in flights:
        for kind, ways in flight.items():
            if way in ways and (error := _error(ways[way])) is not None:
                values.setdefault(kind, []).append(error)
    return {kind: statistics.fmean(v) for kind, v in values.items()}


def _by_type(flights: Sequence[Totals]) -> str:
    kinds = sorted({kind for flight in flights for kind in flight})
    means = {way: _means(flights, way) for way in WAYS}
    rows: list[list[object]] = []
    for kind in kinds:
        totals = [f[kind][CORRECTED] for f in flights if kind in f]
        cases = sum(t["cases"] for t in totals)
        silent = sum(t["silent"] for t in totals)
        met = sum(t["met"] for t in totals)
        rows.append(
            [
                *(kind, len(totals), cases),
                f"{100 * silent / (cases + silent):.0f}%",
                f"{100 * met / cases:.1f}%" if cases else "-",
                *(
                    f"{means[w][kind]:.4f}" if kind in means[w] else "-"
                    for w in WAYS
                ),
            ]
        )
    rows.append(
        [
            *("mean of the types", "", "", "", ""),
            *(
                f"{statistics.fmean(means[w].values()):.4f}"
                if len(means[w]) == len(kinds)
                else "-"
                for w in WAYS
            ),
        ]
    )
    head = ("Type", "Flights", "Cases", "No number", "Met", *WAYS)
    return table(head, rows)


def _by_condition(judged: Sequence[Judged], reading: str) -> str:
    rows = []
    for condition in MAIN:
        flights = [totals_of(f, reading, [condition.name]) for f in judged]
        cells = []
        for way in WAYS:
            means = _means(flights, way)
            cells.append(
                f"{statistics.fmean(means.values()):.4f}" if means else "-"
            )
        rows.append((condition.name, *cells))
    return table(("Condition", *WAYS), rows)


def difference(flight: Totals, way: str) -> float | None:
    """Error of the twin less that of a way, on the same cases.

    Mean of the types of objective of one flight.
    """
    found = []
    for ways in flight.values():
        cases, error, twin = ways.get(way, {}).get("paired", (0, 0.0, 0.0))
        if cases:
            found.append((twin - error) / cases)
    return statistics.fmean(found) if found else None


def _differences(flights: Sequence[Totals]) -> str:
    found = []
    for way in WAYS:
        values = [d for f in flights if (d := difference(f, way)) is not None]
        if way == CORRECTED or not values:
            continue
        low, high = bootstrap_ci(values, statistics.fmean, 2000, seed=SEED)
        found.append(
            (
                *(way, len(values), statistics.fmean(values), low, high),
                sign_flip(values),
            )
        )
    # The announced move was added later and is not a rival of the twin.
    tested = [row for row in found if row[0] != ANNOUNCED]
    corrected = dict(
        zip(
            (row[0] for row in tested),
            holm([row[5] for row in tested]),
            strict=True,
        )
    )
    rows = [
        (
            *(f"twin less {way}", n, f"{mean:+.4f} [{low:+.4f}, {high:+.4f}]"),
            f"{corrected[way]:.4f}" if way in corrected else f"{p:.4f}, alone",
        )
        for way, n, mean, low, high, p in found
    ]
    return table(("Difference", "Flights", "Brier score, 95%", "p"), rows)


def bins_of(
    flights: Sequence[Totals], kind: str, way: str = CORRECTED
) -> list[list[float]]:
    """Tenths of the numbers given: weight, mean said and mean met.

    Every flight has the same weight.
    """
    sums = [[0.0, 0.0, 0.0] for _ in range(BINS)]
    for flight in flights:
        total = flight.get(kind, {}).get(way)
        if not total or not total["cases"]:
            continue
        for mine, place in zip(sums, total["bins"], strict=True):
            for i, value in enumerate(place):
                mine[i] += value / total["cases"]
    return [[w, s / w, m / w] if w else [0.0, 0.0, 0.0] for w, s, m in sums]


def calibration_error(
    flights: Sequence[Totals], kinds: Sequence[str], way: str = CORRECTED
) -> float | None:
    """Return the expected calibration error, mean of the types."""
    found = []
    for kind in kinds:
        bins = bins_of(flights, kind, way)
        total = math.fsum(w for w, _, _ in bins)
        if total:
            found.append(
                math.fsum(w * abs(said - met) for w, said, met in bins) / total
            )
    return statistics.fmean(found) if found else None


def _upper(flights: Sequence[Totals], kinds: Sequence[str]) -> float:
    """Upper limit of the calibration error, resampling the flights."""
    draw = Random(SEED)
    values = sorted(
        error
        for _ in range(RESAMPLES)
        if (
            error := calibration_error(
                draw.choices(flights, k=len(flights)), kinds
            )
        )
        is not None
    )
    return values[math.ceil(CONFIDENCE * len(values)) - 1]


def _calibration(flights: Sequence[Totals]) -> str:
    kinds = sorted({kind for flight in flights for kind in flight})
    rows = []
    for name, chosen in [
        *((kind, [kind]) for kind in kinds),
        ("mean of the types", kinds),
    ]:
        error = calibration_error(flights, chosen)
        if error is None:
            continue
        upper = _upper(flights, chosen)
        rows.append(
            (
                *(name, f"{error:.3f}", f"{upper:.3f}"),
                "yes" if upper < LIMIT else "no",
            )
        )
    head = ("Type", "Error", "Upper limit, 95%", f"Below {LIMIT}")
    return table(head, rows)


def _reliability(flights: Sequence[Totals]) -> str:
    """Compare what was said and what happened; every type counts alike."""
    kinds = sorted({kind for flight in flights for kind in flight})
    sums = [[0.0, 0.0, 0.0] for _ in range(BINS)]
    for kind in kinds:
        bins = bins_of(flights, kind)
        total = math.fsum(w for w, _, _ in bins)
        if not total:
            continue
        for mine, (w, said, met) in zip(sums, bins, strict=True):
            mine[0] += w / total
            mine[1] += w * said / total
            mine[2] += w * met / total
    whole = math.fsum(w for w, _, _ in sums)
    rows = [
        (
            f"{100 * i // BINS} to {100 * (i + 1) // BINS}%",
            f"{100 * w / whole:.1f}%",
            f"{100 * said / w:.0f}%",
            f"{100 * met / w:.0f}%",
        )
        for i, (w, said, met) in enumerate(sums)
        if w
    ]
    return table(("Confidence", "Share", "Mean said", "Met"), rows)


def confidence(judged: Sequence[Judged]) -> list[str]:
    """Write the part of the report about the confidence."""
    exact = [c.name for c in MAIN if sensor_of(c) != RECEIVER]
    text = []
    titles = {
        NOW: "Confidence of the present verdicts",
        SO_FAR: "Confidence of the verdicts about the whole flight",
    }
    for reading in READINGS:
        flights = [totals_of(f, reading, exact) for f in judged]
        if not any(flights):
            continue
        text += [
            f"### {titles[reading]}",
            "Brier score, smaller is better: 0 is perfect and 0.25 is what "
            "saying 50% gives. A case is one vehicle or one pair in one "
            "unknown verdict. The twin gives the corrected number. The "
            "conditions with the realistic receiver are apart, below.",
            _by_type(flights),
            _by_condition(judged, reading),
            _differences(flights),
            "Expected calibration error of the corrected number:",
            _calibration(flights),
            _reliability(flights),
        ]
    return text
