"""Summary of X1: the twin against the other methods (ADR 0012).

The flight is the unit of every test. The two blocks are never mixed, and
the calibration flights appear only as a count, because they are not part
of the evaluation. The measures and the tests are those of the plan; what
was added after the plan was frozen is marked.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from random import Random
from typing import Any

from mission_dt.bench.stats import bootstrap_ci
from mission_dt.monitor import FAILS, HOLDS, UNKNOWN
from mission_dt.monitor.methods import (
    COMPLETE_DATA,
    DEAD_RECKONING,
    LAST_REPORT,
    METHODS,
    TWIN,
)

from .conditions import CONDITIONS, Condition
from .plan import CALIBRATION, PLANNED, RANDOM
from .report import type_of
from .scenario import GROUPS, KINDS

FLIPS = 10_000
CONFIDENCE = 0.95
SEED = 1

Judged = Mapping[str, Any]
Run = Mapping[str, Any]
Measure = Callable[[Run], float | None]


# ------------------------------------------------------------- measures
def _sum(run: Run, where: str, key: str) -> float:
    return math.fsum(s[key] for s in run[where].values())


def unknown_share(run: Run) -> float | None:
    """Share of the outage in which the answer was unknown, in percent."""
    where = "outage" if run["outages"] else "whole"
    asked = _sum(run, where, "asked_s")
    return 100 * _sum(run, where, "unknown_s") / asked if asked else None


def false_calm_share(run: Run) -> float | None:
    """Share of the violated time that was shown as satisfied, in percent.

    None when nothing was violated during the outage.
    """
    where = "outage" if run["outages"] else "whole"
    violated = _sum(run, where, "violated_s")
    if not violated:
        return None
    return 100 * _sum(run, where, "false_calm_s") / violated


def told_share(run: Run) -> float | None:
    """Share of the violated time that was shown as violated, in percent."""
    where = "outage" if run["outages"] else "whole"
    violated = _sum(run, where, "violated_s")
    return 100 * _sum(run, where, "told_s") / violated if violated else None


def false_alarm_share(run: Run) -> float | None:
    """Share of the time without violation shown as violated, in percent."""
    where = "outage" if run["outages"] else "whole"
    calm = _sum(run, where, "asked_s") - _sum(run, where, "violated_s")
    if calm <= 0:
        return None
    return 100 * _sum(run, where, "false_alarm_s") / calm


# ---------------------------------------------------------------- tests
def upper_limit(errors: int, n: int, confidence: float = CONFIDENCE) -> float:
    """Exact upper limit of a share, seen ``errors`` times in ``n``."""
    if errors >= n:
        return 1.0

    def at_most(p: float) -> float:
        return math.fsum(
            math.comb(n, k) * p**k * (1 - p) ** (n - k)
            for k in range(errors + 1)
        )

    low, high = 0.0, 1.0
    for _ in range(60):
        middle = (low + high) / 2
        if at_most(middle) > 1 - confidence:
            low = middle
        else:
            high = middle
    return high


def sign_flip(differences: Sequence[float], seed: int = SEED) -> float:
    """P value of the mean of paired differences, by flipping signs."""
    seen = abs(math.fsum(differences))
    draw = Random(seed)
    extreme = 0
    for _ in range(FLIPS):
        signs = draw.getrandbits(len(differences))
        total = math.fsum(
            d if signs >> i & 1 else -d for i, d in enumerate(differences)
        )
        extreme += abs(total) >= seen - 1e-12
    return (extreme + 1) / (FLIPS + 1)


def holm(values: Sequence[float]) -> list[float]:
    """P values corrected for several comparisons (Holm)."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    corrected, largest = [0.0] * len(values), 0.0
    for rank, i in enumerate(order):
        largest = max(largest, min(1.0, (len(values) - rank) * values[i]))
        corrected[i] = largest
    return corrected


@dataclass(frozen=True)
class Difference:
    """Paired difference of two methods, flight by flight."""

    flights: int
    mean: float
    low: float
    high: float
    p: float


def paired(
    judged: Sequence[Judged],
    condition: str,
    first: str,
    second: str,
    measure: Measure,
) -> Difference | None:
    """Mean of ``first`` less ``second``, with a bootstrap over flights."""
    differences = []
    for flight in judged:
        runs = {
            r["method"]: r
            for r in flight["runs"]
            if r["condition"] == condition
        }
        a, b = measure(runs[first]), measure(runs[second])
        if a is not None and b is not None:
            differences.append(a - b)
    if not differences:
        return None
    low, high = bootstrap_ci(differences, statistics.fmean, 2000, seed=SEED)
    return Difference(
        *(len(differences), statistics.fmean(differences), low, high),
        sign_flip(differences),
    )


# --------------------------------------------------------------- report
def _table(head: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    lines = [head, ["---"] * len(head), *rows]
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in lines)


def _runs(judged: Sequence[Judged], condition: str, method: str) -> list[Run]:
    return [
        r
        for flight in judged
        for r in flight["runs"]
        if r["condition"] == condition and r["method"] == method
    ]


def _mean(runs: Sequence[Run], measure: Measure) -> str:
    values = [v for r in runs if (v := measure(r)) is not None]
    return f"{statistics.fmean(values):.1f}" if values else "-"


def _soundness(judged: Sequence[Judged]) -> str:
    rows = []
    for condition in CONDITIONS:
        runs = _runs(judged, condition.name, TWIN)
        if not runs:
            continue
        flights = sum(r["wrong"] > 0 for r in runs)
        rows.append(
            (
                condition.name,
                "yes" if condition.assumptions_hold else "no",
                len(runs),
                flights,
                f"{100 * upper_limit(flights, len(runs)):.2f}%",
                sum(bool(r["alarm"]) for r in runs),
            )
        )
    head = (
        *("Condition", "Assumptions hold", "Flights"),
        *("With a wrong verdict", "Upper limit, 95%", "With an alarm"),
    )
    return _table(head, rows)


def _by_method(judged: Sequence[Judged], measure: Measure) -> str:
    rows = []
    for condition in CONDITIONS:
        if set(condition.methods) != set(METHODS):
            continue
        precise = _runs(judged, f"{condition.name}-precise", TWIN)
        rows.append(
            (
                condition.name,
                *(
                    _mean(_runs(judged, condition.name, m), measure)
                    for m in METHODS
                ),
                _mean(precise, measure),
            )
        )
    head = ("Condition", *METHODS, "twin, 0.5 m (added)")
    return _table(head, rows)


def _differences(
    judged: Sequence[Judged],
    pairs: Sequence[tuple[str, Measure]],
    conditions: Sequence[Condition],
) -> str:
    found = [
        (condition.name, other, d)
        for condition in conditions
        for other, measure in pairs
        if (d := paired(judged, condition.name, TWIN, other, measure))
    ]
    corrected = holm([d.p for _, _, d in found])
    rows = [
        (
            *(name, f"twin less {other}", d.flights),
            f"{d.mean:+.1f} [{d.low:+.1f}, {d.high:+.1f}]",
            f"{p:.4f}",
        )
        for (name, other, d), p in zip(found, corrected, strict=True)
    ]
    head = ("Condition", "Difference", "Flights", "Points, 95%", "p (Holm)")
    return _table(head, rows)


def _kinds(judged: Sequence[Judged], conditions: Sequence[str]) -> str:
    """Count what the twin said in the end of each planned violation."""
    rows = []
    for kind, objective in KINDS.items():
        cells: list[object] = [kind]
        for condition in conditions:
            counts = {HOLDS: 0, UNKNOWN: 0, FAILS: 0}
            for flight in judged:
                kinds = flight["flight"]["kinds"] or ()
                run = _runs([flight], condition, TWIN)
                for group, planned in zip(GROUPS, kinds, strict=False):
                    if planned != kind or not run:
                        continue
                    finals = [
                        v["final"]
                        for v in run[0]["violations"]
                        if type_of(v["objective"]) == objective
                        and v["group"] == group
                    ]
                    if finals:
                        counts[min(finals)] += 1
            total = sum(counts.values())
            cells.append(
                f"{counts[FAILS]} / {counts[UNKNOWN]} / {counts[HOLDS]}"
                if total
                else "-"
            )
        rows.append(cells)
    return _table(("Kind", *conditions), rows)


def _reasons(judged: Sequence[Judged]) -> str:
    names = ("ALARM", "NO_DATA", "OLD_DATA", "NEAR_LIMIT")
    rows = []
    for condition in CONDITIONS:
        runs = _runs(judged, condition.name, TWIN)
        total = math.fsum(sum(r["reasons"].values()) for r in runs)
        if not total:
            continue
        shares = [
            100 * math.fsum(r["reasons"].get(n, 0.0) for r in runs) / total
            for n in names
        ]
        rows.append((condition.name, *(f"{s:.0f}%" for s in shares)))
    head = ("Condition", "Alarm", "No data", "Old data", "Near the limit")
    return _table(head, rows)


def report(flights: Iterable[Judged]) -> str:
    """Write the summary, in Markdown."""
    by_block: dict[str, list[Judged]] = {}
    codes = set()
    for flight in flights:
        by_block.setdefault(flight["flight"]["block"], []).append(flight)
        codes.add(flight["code"])
    if not by_block:
        return "No flight was judged yet."
    if len(codes) > 1:
        raise ValueError(f"flights judged by different code: {sorted(codes)}")
    calibration = len(by_block.pop(CALIBRATION, []))
    text = [
        "# X1: verdicts of the twin and of the other methods",
        f"Code {codes.pop()}. Calibration flights, not used here: "
        f"{calibration}. In conditions with an outage, times are counted "
        "during the outage of each group; in the others, during the whole "
        "flight. Values are means over flights, in percent.",
    ]
    for block in (PLANNED, RANDOM):
        judged = by_block.get(block, [])
        if not judged:
            continue
        comparable = [c for c in CONDITIONS if set(c.methods) == set(METHODS)]
        text += [
            f"## {block.capitalize()} block: {len(judged)} flights",
            "### Definite verdicts of the twin that the truth contradicts",
            _soundness(judged),
            "### Time in unknown",
            _by_method(judged, unknown_share),
            "### Violated time shown as satisfied",
            _by_method(judged, false_calm_share),
            "### Violated time shown as violated",
            _by_method(judged, told_share),
            "### Time without violation shown as violated",
            _by_method(judged, false_alarm_share),
            "### Difference in time unknown, against the rule of "
            "complete data",
            _differences(judged, [(COMPLETE_DATA, unknown_share)], comparable),
            "### Difference in violated time shown as satisfied",
            _differences(
                judged,
                [
                    (LAST_REPORT, false_calm_share),
                    (DEAD_RECKONING, false_calm_share),
                ],
                comparable,
            ),
            "### Why the twin did not know",
            _reasons(judged),
        ]
        if block == PLANNED:
            text += [
                "### Planned violations by kind: told / unknown / denied",
                "At the end of the mission, by the twin.",
                _kinds(
                    judged,
                    ("loss-0", "outage-5", "outage-15", "outage-5-precise"),
                ),
            ]
    return "\n\n".join(text)
