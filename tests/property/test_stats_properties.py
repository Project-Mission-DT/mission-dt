from __future__ import annotations

import math

from hypothesis import given
from hypothesis import strategies as st

from mission_dt.bench import stats


@given(
    p=st.floats(min_value=0.001, max_value=0.999),
    df=st.integers(min_value=1, max_value=200),
)
def test_t_quantile_inverts_the_cdf(p: float, df: int) -> None:
    t = stats.student_t_quantile(p, df)
    assert math.isclose(stats.student_t_cdf(t, df), p, abs_tol=1e-8)


@given(
    p=st.floats(min_value=0.5, max_value=0.999),
    df=st.integers(min_value=1, max_value=100),
)
def test_t_quantile_shrinks_with_more_degrees_of_freedom(
    p: float, df: int
) -> None:
    assert stats.student_t_quantile(p, df + 1) <= (
        stats.student_t_quantile(p, df) + 1e-9
    )


@given(
    st.lists(st.floats(min_value=-1e6, max_value=1e6), min_size=2, max_size=30)
)
def test_session_spread_brackets_and_is_non_negative(
    values: list[float],
) -> None:
    spread = stats.session_spread(values)
    assert spread.minimum <= spread.mean + 1e-6 * (1 + abs(spread.mean))
    assert spread.mean <= spread.maximum + 1e-6 * (1 + abs(spread.mean))
    assert spread.half_width is not None
    assert spread.half_width >= 0.0
