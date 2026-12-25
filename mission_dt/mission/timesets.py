"""Sets of instants, exact at their limits (ADR 0009).

A *key* ``(t, 0)`` is the instant ``t`` and ``(t, 1)`` is the moment just
after it. Keys are ordered, so every set of instants made of intervals,
open or closed, is a sorted list of spans ``[first key, end key)``:

- the closed interval from a to b is ``[(a, 0), (b, 1))``;
- the open one is ``[(a, 1), (b, 0))``;
- the single instant a is ``[(a, 0), (a, 1))``.

Union, intersection and complement then need no special case for limits.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

Key = tuple[float, int]
Span = tuple[Key, Key]


@dataclass(frozen=True)
class TimeSet:
    """A set of instants: disjoint spans, in order, that do not touch."""

    spans: tuple[Span, ...]

    @staticmethod
    def of(spans: Iterable[Span]) -> TimeSet:
        """Join spans given in any order; empty ones are dropped."""
        joined: list[Span] = []
        for start, end in sorted(s for s in spans if s[0] < s[1]):
            if joined and start <= joined[-1][1]:
                joined[-1] = (joined[-1][0], max(joined[-1][1], end))
            else:
                joined.append((start, end))
        return TimeSet(tuple(joined))

    @staticmethod
    def closed(intervals: Iterable[tuple[float, float]]) -> TimeSet:
        """Union of closed intervals."""
        return TimeSet.of(((a, 0), (b, 1)) for a, b in intervals)

    def __bool__(self) -> bool:
        return bool(self.spans)

    def __and__(self, other: TimeSet) -> TimeSet:
        return at_least(2, (self, other))

    def __or__(self, other: TimeSet) -> TimeSet:
        return TimeSet.of(self.spans + other.spans)

    def missing_in(self, domain: TimeSet) -> TimeSet:
        """Instants of the domain that are not in this set."""
        left: list[Span] = []
        for start, end in domain.spans:
            at = start
            for a, b in self.spans:
                if b <= at:
                    continue
                if a >= end:
                    break
                left.append((at, a))
                at = b
            left.append((at, end))
        return TimeSet.of(left)

    def contains(self, t: float) -> bool:
        """Tell whether the instant ``t`` is in the set."""
        return any(a <= (t, 0) < b for a, b in self.spans)

    def before(self, seconds: float) -> TimeSet:
        """Instants t such that some instant of [t, t + seconds] is here."""
        return TimeSet.of(
            ((start[0] - seconds, start[1]), end) for start, end in self.spans
        )

    @property
    def first(self) -> Key | None:
        """First key, or None when the set is empty."""
        return self.spans[0][0] if self.spans else None


def at_least(count: int, sets: Sequence[TimeSet]) -> TimeSet:
    """Instants that belong to ``count`` of the sets or more."""
    changes: list[tuple[Key, int]] = []
    for item in sets:
        for start, end in item.spans:
            changes += [(start, 1), (end, -1)]
    changes.sort()
    spans: list[Span] = []
    level = 0
    since: Key | None = None
    for i, (key, step) in enumerate(changes):
        level += step
        if i + 1 < len(changes) and changes[i + 1][0] == key:
            continue
        if level >= count and since is None:
            since = key
        elif level < count and since is not None:
            spans.append((since, key))
            since = None
    return TimeSet(tuple(spans))
