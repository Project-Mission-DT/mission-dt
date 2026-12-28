"""Statistical tools of the analysis of X1, and its tables."""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from random import Random

FLIPS = 10_000
CONFIDENCE = 0.95
SEED = 1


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


def table(head: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    """Write a table in Markdown."""
    lines = [head, ["---"] * len(head), *rows]
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in lines)
