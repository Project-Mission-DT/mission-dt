"""Properties of the channel models used by the tests and by P1."""

from __future__ import annotations

import random

from hypothesis import given
from hypothesis import strategies as st

from mission_dt.bench.traces import (
    GilbertElliott,
    bernoulli_mask,
    deliver,
    gilbert_elliott_mask,
)

prob = st.floats(0.0, 1.0, allow_nan=False)


@st.composite
def channels(draw: st.DrawFn):
    n = draw(st.integers(0, 50))
    return (
        list(range(n)),
        draw(st.lists(st.integers(0, 20), min_size=n, max_size=n)),
        draw(st.lists(st.booleans(), min_size=n, max_size=n)),
        draw(st.lists(st.integers(0, 6), min_size=n, max_size=n)),
        draw(st.lists(st.booleans(), min_size=n, max_size=n)),
    )


@given(channels())
def test_deliver_conserves_messages(channel) -> None:
    msgs, sent, lost, delay, dup = channel
    arrivals = deliver(msgs, sent, lost, delay, dup)
    delivered = [m for batch in arrivals.values() for m in batch]
    expected = sum((1 + d) for lo, d in zip(lost, dup, strict=True) if not lo)
    assert len(delivered) == expected
    assert set(delivered) == {
        m for m, lo in zip(msgs, lost, strict=True) if not lo
    }


@given(channels())
def test_messages_never_arrive_before_they_are_sent(channel) -> None:
    msgs, sent, lost, delay, dup = channel
    for frame, batch in deliver(msgs, sent, lost, delay, dup).items():
        for m in batch:
            assert frame == sent[m] + delay[m]
            assert frame >= sent[m]


@given(st.integers(0, 200), prob, st.integers(0, 2**32))
def test_bernoulli_mask_length_and_extremes(n, p, seed) -> None:
    mask = bernoulli_mask(n, p, random.Random(seed))
    assert len(mask) == n
    if p == 0.0:
        assert not any(mask)
    if p == 1.0:
        assert all(mask)


@given(
    st.integers(0, 200),
    st.floats(0.01, 1.0),
    st.floats(0.01, 1.0),
    st.integers(0, 2**32),
)
def test_gilbert_elliott_extremes(n, p_gb, p_bg, seed) -> None:
    never = GilbertElliott(p_gb, p_bg, loss_good=0.0, loss_bad=0.0)
    always = GilbertElliott(p_gb, p_bg, loss_good=1.0, loss_bad=1.0)
    assert not any(gilbert_elliott_mask(n, never, random.Random(seed)))
    assert all(gilbert_elliott_mask(n, always, random.Random(seed)))
    assert 0.0 <= never.stationary_loss <= always.stationary_loss == 1.0
