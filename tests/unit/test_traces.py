from __future__ import annotations

import random

import pytest

from mission_dt.bench.traces import (
    GilbertElliott,
    bernoulli_mask,
    deliver,
    gilbert_elliott_mask,
)


def test_stationary_values() -> None:
    ge = GilbertElliott(p_gb=0.1, p_bg=0.4, loss_good=0.0, loss_bad=1.0)
    assert ge.stationary_bad == pytest.approx(0.2)
    assert ge.stationary_loss == pytest.approx(0.2)
    assert ge.mean_burst == pytest.approx(2.5)
    assert GilbertElliott(0.1, 0.0).mean_burst == float("inf")


@pytest.mark.parametrize(
    "kwargs",
    [
        {"p_gb": -0.1, "p_bg": 0.5},
        {"p_gb": 0.1, "p_bg": 1.5},
        {"p_gb": 0.1, "p_bg": 0.5, "loss_bad": 2.0},
        {"p_gb": 0.0, "p_bg": 0.0},
    ],
)
def test_invalid_parameters(kwargs: dict) -> None:
    with pytest.raises(ValueError, match=r"probability|both be zero"):
        GilbertElliott(**kwargs)


def test_bernoulli_rate() -> None:
    mask = bernoulli_mask(20_000, 0.1, random.Random(1))
    assert len(mask) == 20_000
    assert sum(mask) / len(mask) == pytest.approx(0.1, abs=0.01)
    assert bernoulli_mask(0, 0.5, random.Random(1)) == []
    with pytest.raises(ValueError, match="probability"):
        bernoulli_mask(5, 1.5, random.Random(1))


def test_gilbert_elliott_long_run_loss_and_bursts() -> None:
    ge = GilbertElliott(p_gb=0.05, p_bg=0.25)
    mask = gilbert_elliott_mask(100_000, ge, random.Random(2))
    assert sum(mask) / len(mask) == pytest.approx(ge.stationary_loss, abs=0.01)
    bursts, run = [], 0
    for lost in mask:
        if lost:
            run += 1
        elif run:
            bursts.append(run)
            run = 0
    assert sum(bursts) / len(bursts) == pytest.approx(ge.mean_burst, rel=0.1)


def test_gilbert_elliott_is_reproducible_and_can_start_bad() -> None:
    ge = GilbertElliott(p_gb=0.2, p_bg=0.2)
    a = gilbert_elliott_mask(500, ge, random.Random(5))
    b = gilbert_elliott_mask(500, ge, random.Random(5))
    assert a == b
    first = gilbert_elliott_mask(1, ge, random.Random(5), start_bad=True)
    assert first == [True]
    with pytest.raises(ValueError, match="n must be"):
        gilbert_elliott_mask(-1, ge, random.Random(5))


def test_deliver_delay_loss_and_duplication() -> None:
    msgs = ["m0", "m1", "m2", "m3"]
    arrivals = deliver(
        msgs,
        send_frame=[0, 1, 2, 3],
        lost=[False, True, False, False],
        delay_frames=[2, 0, 0, 1],
        duplicated=[False, False, True, False],
    )
    assert arrivals == {2: ["m0", "m2", "m2"], 4: ["m3"]}


def test_deliver_reorders_with_unequal_delays() -> None:
    arrivals = deliver(
        ["old", "new"], [0, 1], [False, False], delay_frames=[3, 0]
    )
    assert arrivals == {3: ["old"], 1: ["new"]}


def test_deliver_checks_lengths_and_signs() -> None:
    with pytest.raises(ValueError, match="same length"):
        deliver(["a"], [0, 1], [False], [0])
    with pytest.raises(ValueError, match="same length"):
        deliver(["a"], [0], [False], [0], duplicated=[False, True])
    with pytest.raises(ValueError, match=">= 0"):
        deliver(["a"], [0], [False], [-1])
