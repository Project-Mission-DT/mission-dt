"""Channel models for telemetry traces: loss, bursts, delay, duplication.

Pure, seeded functions. The property-based tests use them to drive the
mission model with lossy, late, duplicated and reordered telemetry; the
link emulator of package P1 reuses them.

Gilbert-Elliott model: a two-state Markov chain with a good state G and a
bad state B. ``p_gb`` is the probability of moving from G to B at each
message and ``p_bg`` from B to G; a message is lost with probability
``loss_good`` in G and ``loss_bad`` in B.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class GilbertElliott:
    """Parameters of a Gilbert-Elliott burst-loss channel."""

    p_gb: float
    p_bg: float
    loss_good: float = 0.0
    loss_bad: float = 1.0

    def __post_init__(self) -> None:
        for name in ("p_gb", "p_bg", "loss_good", "loss_bad"):
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be a probability: {value}")
        if self.p_gb + self.p_bg == 0.0:
            raise ValueError("p_gb and p_bg cannot both be zero")

    @property
    def stationary_bad(self) -> float:
        """Long-run fraction of messages sent in the bad state."""
        return self.p_gb / (self.p_gb + self.p_bg)

    @property
    def stationary_loss(self) -> float:
        """Long-run loss rate of the channel."""
        pb = self.stationary_bad
        return (1.0 - pb) * self.loss_good + pb * self.loss_bad

    @property
    def mean_burst(self) -> float:
        """Mean number of consecutive messages sent in the bad state."""
        return float("inf") if self.p_bg == 0.0 else 1.0 / self.p_bg


def bernoulli_mask(n: int, p: float, rng: random.Random) -> list[bool]:
    """Independent losses: element i is True when message i is lost."""
    if not 0.0 <= p <= 1.0:
        raise ValueError(f"p must be a probability: {p}")
    if n < 0:
        raise ValueError("n must be >= 0")
    return [rng.random() < p for _ in range(n)]


def gilbert_elliott_mask(
    n: int,
    model: GilbertElliott,
    rng: random.Random,
    start_bad: bool | None = None,
) -> list[bool]:
    """Burst losses: element i is True when message i is lost.

    The chain starts in its stationary distribution unless ``start_bad``
    fixes the first state.
    """
    if n < 0:
        raise ValueError("n must be >= 0")
    bad = (
        rng.random() < model.stationary_bad if start_bad is None else start_bad
    )
    mask = []
    for _ in range(n):
        p_loss = model.loss_bad if bad else model.loss_good
        mask.append(rng.random() < p_loss)
        # stay in B unless it recovers; move to B from G with p_gb
        bad = rng.random() >= model.p_bg if bad else rng.random() < model.p_gb
    return mask


def deliver(
    messages: Sequence[T],
    send_frame: Sequence[int],
    lost: Sequence[bool],
    delay_frames: Sequence[int],
    duplicated: Sequence[bool] | None = None,
) -> dict[int, list[T]]:
    """Frame at which each surviving message arrives, in arrival order.

    Message i is sent at frame ``send_frame[i]`` and, unless lost, arrives
    ``delay_frames[i]`` frames later. A duplicated message arrives twice
    in the same frame. Different delays reorder messages. Within a frame,
    messages keep their sending order. Frames with no arrival are absent
    from the result.
    """
    n = len(messages)
    if duplicated is None:
        duplicated = [False] * n
    if not (len(send_frame) == len(lost) == len(delay_frames) == n):
        raise ValueError("all sequences must have the same length")
    if len(duplicated) != n:
        raise ValueError("all sequences must have the same length")
    arrivals: dict[int, list[T]] = {}
    for i in range(n):
        if lost[i]:
            continue
        if delay_frames[i] < 0 or send_frame[i] < 0:
            raise ValueError("frames and delays must be >= 0")
        frame = send_frame[i] + delay_frames[i]
        copies = 2 if duplicated[i] else 1
        arrivals.setdefault(frame, []).extend([messages[i]] * copies)
    return arrivals
