from __future__ import annotations

import math
import random
import statistics

import pytest

from mission_dt.bench import stats
from mission_dt.bench.records import (
    ROLE_CALIBRATION,
    ROLE_EVALUATION,
    STATUS_EXCLUDED,
    STATUS_FAILED,
    STATUS_OK,
    TrialRecord,
)
from mission_dt.bench.stats import (
    bootstrap_ci,
    compare,
    paired_differences,
    rank_percentile,
    statistic_by_name,
    summarize,
)


def record(
    method: str,
    seed: int,
    value: float,
    config: dict | None = None,
    role: str = ROLE_EVALUATION,
    status: str = STATUS_OK,
) -> TrialRecord:
    return TrialRecord(
        number=seed,
        experiment="T",
        run_id="r",
        config=config or {"n": 1},
        method=method,
        seed=seed,
        role=role,
        status=status,
        metrics={"err": value},
        started_utc="2026-12-20T00:00:00+00:00",
        duration_s=1.0,
    )


def paper1_pctl(v: list[float], p: float) -> float:
    # rule of pctl() in experiments/run_e1.py (Paper 1)
    s = sorted(v)
    return s[min(len(s) - 1, int(p / 100.0 * len(s)))]


@pytest.mark.parametrize("p", [0, 1, 50, 95, 99, 100])
def test_rank_percentile_follows_the_paper_rule(p: float) -> None:
    rng = random.Random(7)
    values = [rng.uniform(0, 10) for _ in range(137)]
    assert rank_percentile(values, p) == paper1_pctl(values, p)


def test_rank_percentile_rejects_bad_input() -> None:
    with pytest.raises(ValueError, match="empty"):
        rank_percentile([], 50)
    with pytest.raises(ValueError, match="p must be"):
        rank_percentile([1.0], 101)


def test_statistic_by_name() -> None:
    assert statistic_by_name("median")([1.0, 2.0, 9.0]) == 2.0
    assert statistic_by_name("mean")([1.0, 2.0, 9.0]) == 4.0
    with pytest.raises(ValueError, match="unknown statistic"):
        statistic_by_name("mode")


def test_summarize() -> None:
    s = summarize([1.0, 2.0, 3.0, 10.0])
    assert s.n == 4
    assert s.mean == 4.0
    assert s.median == 2.5
    assert s.minimum == 1.0
    assert s.maximum == 10.0
    assert s.sd == pytest.approx(statistics.stdev([1.0, 2.0, 3.0, 10.0]))
    assert summarize([5.0]).sd is None
    with pytest.raises(ValueError, match="empty"):
        summarize([])


def test_bootstrap_is_reproducible_and_brackets_the_estimate() -> None:
    values = [float(x) for x in range(20)]
    a = bootstrap_ci(values, statistics.fmean, 2000, 0.95, seed=3)
    b = bootstrap_ci(values, statistics.fmean, 2000, 0.95, seed=3)
    assert a == b
    assert a[0] < statistics.fmean(values) < a[1]


def test_bootstrap_of_one_value_is_degenerate() -> None:
    assert bootstrap_ci([4.2], statistics.median) == (4.2, 4.2)


def test_bootstrap_rejects_bad_arguments() -> None:
    with pytest.raises(ValueError, match="empty"):
        bootstrap_ci([], statistics.median)
    with pytest.raises(ValueError, match="resamples"):
        bootstrap_ci([1.0, 2.0], statistics.median, resamples=0)
    with pytest.raises(ValueError, match="confidence"):
        bootstrap_ci([1.0, 2.0], statistics.median, confidence=1.0)


def test_bootstrap_coverage_of_the_mean_is_close_to_nominal() -> None:
    rng = random.Random(11)
    hits, reps = 0, 200
    for i in range(reps):
        sample = [rng.gauss(0.0, 1.0) for _ in range(30)]
        lo, hi = bootstrap_ci(sample, statistics.fmean, 400, 0.95, seed=i)
        hits += lo <= 0.0 <= hi
    # nominal 95%; the percentile bootstrap undercovers slightly at n=30
    assert 0.85 <= hits / reps <= 0.99


def test_paired_differences_pair_by_seed_and_ignore_other_trials() -> None:
    records = [
        record("a", 1, 10.0),
        record("b", 1, 7.0),
        record("a", 2, 4.0),
        record("b", 2, 5.0),
        record("a", 3, 9.0),  # b missing for seed 3: unpaired
        record("b", 4, 1.0, status=STATUS_FAILED),
        record("a", 5, 1.0, status=STATUS_EXCLUDED),
        record("b", 5, 1.0),
        record("a", 9, 100.0, role=ROLE_CALIBRATION),
        record("b", 9, 0.0, role=ROLE_CALIBRATION),
        record("c", 1, 50.0),
    ]
    diffs = paired_differences(records, "err", "a", "b")
    values, unpaired = diffs['{"n": 1}']
    assert values == [3.0, -1.0]
    assert unpaired == [3, 5]


def test_compare_per_configuration() -> None:
    records = []
    for cfg in ({"n": 1}, {"n": 2}):
        for seed in range(1, 11):
            records.append(record("a", seed, 10.0 + seed, cfg))
            records.append(record("b", seed, 8.0 + seed, cfg))
    results = compare(records, "err", "a", "b", "median", 500, 0.95)
    assert [r.config for r in results] == ['{"n": 1}', '{"n": 2}']
    for r in results:
        assert r.n_pairs == 10
        assert r.estimate == 2.0
        assert (r.ci_low, r.ci_high) == (2.0, 2.0)
        assert r.unpaired_seeds == ()


@pytest.mark.parametrize(
    ("p", "df", "expected"),
    [
        (0.975, 1, 12.7062047),
        (0.975, 4, 2.7764451),
        (0.975, 9, 2.2621572),
        (0.975, 30, 2.0422725),
        (0.995, 2, 9.9248432),
        (0.95, 10, 1.8124611),
    ],
)
def test_student_t_quantile_matches_tables(
    p: float, df: int, expected: float
) -> None:
    assert stats.student_t_quantile(p, df) == pytest.approx(expected, abs=1e-6)


def test_student_t_quantile_is_symmetric_and_inverts_the_cdf() -> None:
    assert stats.student_t_quantile(0.025, 4) == pytest.approx(
        -stats.student_t_quantile(0.975, 4)
    )
    assert stats.student_t_quantile(0.5, 7) == pytest.approx(0.0, abs=1e-9)
    t = stats.student_t_quantile(0.9, 3)
    assert stats.student_t_cdf(t, 3) == pytest.approx(0.9, abs=1e-9)
    assert stats.student_t_cdf(0.0, 5) == pytest.approx(0.5)


def test_student_t_rejects_bad_input() -> None:
    with pytest.raises(ValueError, match="p must"):
        stats.student_t_quantile(1.0, 3)
    with pytest.raises(ValueError, match="df"):
        stats.student_t_cdf(1.0, 0)


def test_session_spread_gives_the_prediction_half_width() -> None:
    spread = stats.session_spread([1.0, 2.0, 3.0, 4.0, 5.0])
    sd = math.sqrt(2.5)
    assert spread.k == 5
    assert spread.mean == pytest.approx(3.0)
    assert spread.sd == pytest.approx(sd)
    assert (spread.minimum, spread.maximum) == (1.0, 5.0)
    assert spread.half_width == pytest.approx(
        2.7764451 * sd * math.sqrt(1.2), rel=1e-6
    )


def test_session_spread_of_one_session_has_no_interval() -> None:
    spread = stats.session_spread([4.0])
    assert spread.sd is None
    assert spread.half_width is None
    with pytest.raises(ValueError, match="no sessions"):
        stats.session_spread([])
    with pytest.raises(ValueError, match="level"):
        stats.session_spread([1.0, 2.0], level=1.0)
