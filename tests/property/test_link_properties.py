"""Properties of the emulated links (mission_dt.link, ADR 0006)."""

from __future__ import annotations

import math

from hypothesis import given
from hypothesis import strategies as st

from mission_dt.link import UP, Link, LinkProfile, Window

seeds = st.integers(0, 2**32)
probabilities = st.floats(0.0, 1.0, allow_nan=False)
delays = st.floats(0.0, 500.0, allow_nan=False)


@given(seeds, delays, delays)
def test_delays_stay_inside_their_band(
    seed: int, delay: float, jitter: float
) -> None:
    link = Link("v", UP, LinkProfile(delay_ms=delay, jitter_ms=jitter), seed)
    for i in range(1, 101):
        lost, d = link.base_fate(i)
        assert not lost
        assert max(0.0, delay - jitter) - 1e-9 <= d <= delay + jitter + 1e-9


@given(seeds, probabilities)
def test_bernoulli_loss_rate_is_close_to_p(seed: int, p: float) -> None:
    n = 4000
    link = Link("v", UP, LinkProfile(loss="bernoulli", p=p), seed)
    rate = sum(link.base_fate(i)[0] for i in range(1, n + 1)) / n
    tolerance = 6 * math.sqrt(p * (1 - p) / n) + 1e-9
    assert abs(rate - p) <= tolerance


@given(seeds, delays)
def test_without_jitter_order_is_kept(seed: int, delay: float) -> None:
    link = Link("v", UP, LinkProfile(delay_ms=delay), seed)
    arrivals = [0.12 * i + link.base_fate(i)[1] / 1e3 for i in range(1, 60)]
    assert arrivals == sorted(arrivals)


@given(seeds, st.permutations(list(range(1, 41))))
def test_fates_do_not_depend_on_query_order(
    seed: int, order: list[int]
) -> None:
    prof = LinkProfile(loss="bernoulli", p=0.3, delay_ms=20, jitter_ms=15)
    a = Link("v", UP, prof, seed)
    b = Link("v", UP, prof, seed)
    first = {i: a.base_fate(i) for i in range(1, 41)}
    second = {i: b.base_fate(i) for i in order}
    assert first == second


@given(
    seeds,
    st.floats(0.0, 10.0, allow_nan=False),
    st.floats(0.01, 10.0, allow_nan=False),
    st.floats(0.0, 20.0, allow_nan=False),
)
def test_every_message_in_an_outage_is_lost(
    seed: int, start: float, length: float, t: float
) -> None:
    window = Window(start, start + length)
    link = Link("v", UP, LinkProfile(outages=(window,)), seed)
    fate = link.fate(1, t)
    assert fate.delivered == (not window.contains(t))
