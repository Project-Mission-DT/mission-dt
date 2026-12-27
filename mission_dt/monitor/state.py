"""Three-valued verdicts of conditions over a stretch of time.

A verdict is an integer: 1 when the condition holds at every instant of
the stretch, -1 when it fails at every instant, and 0 when the telemetry
does not tell. The numbers follow the truth order, so "and" is the
minimum, "or" is the maximum and "not" changes the sign.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping

from ..mission.objectives import (
    And,
    Apart,
    AtLeast,
    AtMost,
    Atom,
    Condition,
    CountAtLeast,
    Inside,
    Near,
    Not,
    Or,
    ReachedBefore,
)
from .sets import Known

HOLDS, UNKNOWN, FAILS = 1, 0, -1


def _distance(a: Known, b: Known, limit: float) -> tuple[float, float]:
    """Smallest and largest distance; stops when the limit is decided."""
    (al, ah), (bl, bh) = a.interval("altitude"), b.interval("altitude")
    up_low = max(0.0, al - bh, bl - ah)
    up_high = max(ah - bl, bh - al)
    low, high = 0.0, math.inf
    for p in a.discs[:3]:
        for q in b.discs[:3]:
            flat = math.hypot(p[1] - q[1], p[2] - q[2])
            reach = p[0] + q[0]
            low = max(low, math.hypot(max(0.0, flat - reach), up_low))
            high = min(high, math.hypot(flat + reach, up_high))
            if low > limit or high < limit:
                return low, high
    return low, high


def atom_verdict(atom: Atom, sets: Mapping[str, Known]) -> int:
    """Verdict of an atomic condition for the sets of its vehicles."""
    match atom:
        case Inside(vehicle, region):
            for radius, east, north in sets[vehicle].discs:
                margin = region.margin((east, north))
                if margin > radius:
                    return HOLDS
                if margin < -radius:
                    return FAILS
            return UNKNOWN
        case AtLeast(vehicle, name, bound):
            low, high = sets[vehicle].interval(name)
            return (low > bound) - (high < bound)
        case AtMost(vehicle, name, bound):
            low, high = sets[vehicle].interval(name)
            return (high < bound) - (low > bound)
        case Apart(first, second, distance):
            low, high = _distance(sets[first], sets[second], distance)
            return (low > distance) - (high < distance)
        case Near(first, second, distance):
            low, high = _distance(sets[first], sets[second], distance)
            return (high < distance) - (low > distance)


def kleene(
    condition: Condition, value: Callable[[Atom | ReachedBefore], int]
) -> int:
    """Combine the verdicts of the parts (Kleene's strong logic)."""
    match condition:
        case Not(part):
            return -kleene(part, value)
        case And(parts):
            return min(kleene(p, value) for p in parts)
        case Or(parts):
            return max(kleene(p, value) for p in parts)
        case CountAtLeast(count, parts):
            verdicts = sorted((kleene(p, value) for p in parts), reverse=True)
            return verdicts[count - 1]
        case _:
            return value(condition)
