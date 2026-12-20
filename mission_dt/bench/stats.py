"""Trial-level statistics (decision D35, Note 4 of the thesis material).

The unit of analysis is the trial: one complete mission run with one
seed. Frames and messages of one trial are not independent samples and
are never pooled here. Methods are compared on the same seeds (paired
design); the result is a statistic of the per-seed differences with a
percentile bootstrap interval that resamples whole trials.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass

from .records import (
    ROLE_EVALUATION,
    STATUS_OK,
    TrialRecord,
    config_key,
)

Statistic = Callable[[Sequence[float]], float]


def rank_percentile(values: Sequence[float], p: float) -> float:
    """Percentile by the rank rule of the Paper 1 scripts.

    Returns ``sorted(values)[min(n - 1, int(p / 100 * n))]``, the rule of
    ``pctl`` in ``experiments/run_e1.py``, so X0 values stay comparable
    with E1 to E6.
    """
    if not values:
        raise ValueError("percentile of an empty sequence")
    if not 0.0 <= p <= 100.0:
        raise ValueError("p must be in [0, 100]")
    s = sorted(values)
    return s[min(len(s) - 1, int(p / 100.0 * len(s)))]


def statistic_by_name(name: str) -> Statistic:
    """Return the summary function called ``name`` (median or mean)."""
    if name == "median":
        return statistics.median
    if name == "mean":
        return statistics.fmean
    raise ValueError(f"unknown statistic {name!r}")


@dataclass(frozen=True)
class Summary:
    """Descriptive statistics of one metric over trials."""

    n: int
    mean: float
    sd: float | None
    median: float
    minimum: float
    maximum: float


def summarize(values: Sequence[float]) -> Summary:
    """Describe a non-empty sequence of trial values."""
    if not values:
        raise ValueError("cannot summarise an empty sequence")
    sd = statistics.stdev(values) if len(values) > 1 else None
    return Summary(
        n=len(values),
        mean=statistics.fmean(values),
        sd=sd,
        median=statistics.median(values),
        minimum=min(values),
        maximum=max(values),
    )


def bootstrap_ci(
    values: Sequence[float],
    statistic: Statistic,
    resamples: int = 10_000,
    confidence: float = 0.95,
    seed: int = 0,
) -> tuple[float, float]:
    """Percentile bootstrap interval of ``statistic(values)``.

    Each value is one trial (or one per-seed difference), so resampling
    the values resamples whole trials. The generator is seeded, so the
    interval is reproducible. With one value the interval is degenerate.
    """
    if not values:
        raise ValueError("bootstrap of an empty sequence")
    if resamples < 1:
        raise ValueError("resamples must be >= 1")
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence must be in (0, 1)")
    n = len(values)
    if n == 1:
        v = statistic(values)
        return (v, v)
    rng = random.Random(seed)
    boots = sorted(
        statistic([values[rng.randrange(n)] for _ in range(n)])
        for _ in range(resamples)
    )
    alpha = (1.0 - confidence) / 2.0
    lo = boots[max(0, math.floor(alpha * resamples))]
    hi = boots[min(resamples - 1, math.ceil((1.0 - alpha) * resamples) - 1)]
    return (lo, hi)


@dataclass(frozen=True)
class PairedResult:
    """Paired comparison of two methods on one metric and configuration."""

    config: str
    method_a: str
    method_b: str
    metric: str
    statistic: str
    n_pairs: int
    estimate: float
    ci_low: float
    ci_high: float
    unpaired_seeds: tuple[int, ...]


def paired_differences(
    records: Iterable[TrialRecord],
    metric: str,
    method_a: str,
    method_b: str,
) -> dict[str, tuple[list[float], list[int]]]:
    """Per-seed differences ``a - b`` grouped by configuration.

    Only included evaluation trials (status ok) count. A seed present for
    one method only is reported as unpaired and left out. Returns, per
    configuration key, the differences (ordered by seed) and the unpaired
    seeds.
    """
    by_cfg: dict[str, dict[str, dict[int, float]]] = {}
    for r in records:
        if r.role != ROLE_EVALUATION or r.status != STATUS_OK:
            continue
        if r.method not in (method_a, method_b):
            continue
        cfg = by_cfg.setdefault(config_key(r.config), {})
        cfg.setdefault(r.method, {})[r.seed] = float(r.metrics[metric])
    out: dict[str, tuple[list[float], list[int]]] = {}
    for key, per_method in by_cfg.items():
        a = per_method.get(method_a, {})
        b = per_method.get(method_b, {})
        common = sorted(set(a) & set(b))
        unpaired = sorted(set(a) ^ set(b))
        out[key] = ([a[s] - b[s] for s in common], unpaired)
    return out


def compare(
    records: Sequence[TrialRecord],
    metric: str,
    method_a: str,
    method_b: str,
    statistic: str = "median",
    resamples: int = 10_000,
    confidence: float = 0.95,
    seed: int = 0,
) -> list[PairedResult]:
    """Paired comparison per configuration, with bootstrap intervals."""
    fn = statistic_by_name(statistic)
    results = []
    diffs = paired_differences(records, metric, method_a, method_b)
    for key in sorted(diffs):
        values, unpaired = diffs[key]
        if not values:
            continue
        lo, hi = bootstrap_ci(values, fn, resamples, confidence, seed)
        results.append(
            PairedResult(
                config=key,
                method_a=method_a,
                method_b=method_b,
                metric=metric,
                statistic=statistic,
                n_pairs=len(values),
                estimate=fn(values),
                ci_low=lo,
                ci_high=hi,
                unpaired_seeds=tuple(unpaired),
            )
        )
    return results
