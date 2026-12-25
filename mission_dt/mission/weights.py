"""Weights of the objectives of one priority level (ADR 0008).

The operator ranks the objectives and, if desired, says how much more
important each one is than the next. The cardinal sum reciprocal formula
turns the answer into weights that add up to 1. Weights compare the
objectives of one level only and never change a verdict.
"""

from __future__ import annotations

import itertools
import math
from collections.abc import Sequence

EQUAL = "equal"
SLIGHTLY = "slightly"
CLEARLY = "clearly"
MUCH = "much"
STEPS = {EQUAL: 0, SLIGHTLY: 1, CLEARLY: 2, MUCH: 3}
"""Steps between two neighbours of the ranking, for each answer."""


def weights_from_ranking(importance: Sequence[str]) -> tuple[float, ...]:
    """Weights of a ranking of ``len(importance) + 1`` objectives.

    ``importance[i]`` says how much more important objective ``i`` is than
    objective ``i + 1``: ``equal``, ``slightly``, ``clearly`` or ``much``.
    ``slightly`` everywhere gives the sum reciprocal weights.
    """
    positions = [1]
    for answer in importance:
        if answer not in STEPS:
            raise ValueError(
                f"importance must be one of {', '.join(STEPS)}: {answer!r}"
            )
        positions.append(positions[-1] + STEPS[answer])
    last = positions[-1]
    raw = [1 / u + (last + 1 - u) / last for u in positions]
    total = math.fsum(raw)
    return tuple(value / total for value in raw)


def weights_from_numbers(numbers: Sequence[float]) -> tuple[float, ...]:
    """Scale the operator's own numbers so that they add up to 1.

    The numbers follow the ranking, so none may be above the one before.
    """
    if not numbers:
        raise ValueError("no weights given")
    if any(not math.isfinite(x) or x < 0 for x in numbers):
        raise ValueError("weights must be finite and not negative")
    if any(b > a for a, b in itertools.pairwise(numbers)):
        raise ValueError("weights must follow the ranking, largest first")
    total = math.fsum(numbers)
    if total <= 0:
        raise ValueError("at least one weight must be above zero")
    return tuple(x / total for x in numbers)
