"""Random numbers of X1: every one comes from the master seed.

The master seed is drawn once, after the plan is frozen. The seed of a
flight is a hash of the master seed and of the name of the flight, so a
flight does not depend on the order in which the others are flown.
"""

from __future__ import annotations

import hashlib
import random
import re
from collections.abc import Sequence
from typing import TypeVar

T = TypeVar("T")

SEED_DIGITS = 32
"""The master seed has 128 bits: 32 hexadecimal digits."""


def master_seed(text: str) -> str:
    """Clean a master seed typed by a person, or raise ValueError.

    Spaces between the bytes, as random.org prints them, are accepted.
    """
    seed = re.sub(r"\s+", "", text).lower()
    if not re.fullmatch(rf"[0-9a-f]{{{SEED_DIGITS}}}", seed):
        raise ValueError(
            f"the seed must have {SEED_DIGITS} hexadecimal digits (0 to 9 "
            f"and a to f); this one has {len(seed)} characters"
        )
    return seed


def derive(master: str, name: str) -> int:
    """Seed of one use of the master seed, 63 bits."""
    digest = hashlib.sha256(f"{master}/{name}".encode()).digest()
    return int.from_bytes(digest[:8], "big") >> 1


class Draw:
    """Draws from one seed.

    Only ``random()`` is used: it is the one method whose sequence Python
    promises to keep in every version.
    """

    def __init__(self, seed: int) -> None:
        self._random = random.Random(seed).random

    def between(self, low: float, high: float) -> float:
        """Uniform number from ``low`` to ``high``."""
        return low + (high - low) * self._random()

    def chance(self, probability: float) -> bool:
        """Return true with the probability given."""
        return self._random() < probability

    def one_of(self, items: Sequence[T]) -> T:
        """One of the items, all equally likely."""
        return items[int(self._random() * len(items))]

    def shuffled(self, items: Sequence[T]) -> list[T]:
        """Return the items in random order (Fisher and Yates)."""
        result = list(items)
        for i in range(len(result) - 1, 0, -1):
            j = int(self._random() * (i + 1))
            result[i], result[j] = result[j], result[i]
        return result
