"""Where a vehicle can be: uncertainty sets over a stretch of time.

The horizontal set is kept as a few discs that all contain the vehicle.
Each report gives one from the largest rate and, when a velocity and an
acceleration limit exist, one from the velocity. When two discs of
different reports overlap only in part, the smallest disc around their
overlap is added. The altitude and the signals are intervals.
"""

from __future__ import annotations

import bisect
import math
from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass, field

from ..mission.objectives import ALTITUDE
from ..mission.spec import Limits, SignalLimits

Disc = tuple[float, float, float]  # radius, east, north
Interval = tuple[float, float]
ANY: Interval = (-math.inf, math.inf)


@dataclass(frozen=True, slots=True)
class Report:
    """What one message says about its vehicle at ``tau``."""

    tau: float
    seq: int
    east: float
    north: float
    altitude: float
    velocity: tuple[float, float] | None = None
    signals: Mapping[str, float] = field(default_factory=dict)

    def quantity(self, name: str) -> float | None:
        """Altitude or a signal, or None when it was not sent."""
        return self.altitude if name == ALTITUDE else self.signals.get(name)


@dataclass(slots=True)
class Known:
    """Set of one vehicle over one stretch of time."""

    discs: tuple[Disc, ...]
    reports: tuple[Report, ...]
    age: tuple[float, ...]
    limits: Limits

    def interval(self, name: str) -> Interval:
        """Interval of the altitude or of a signal."""
        low, high = ANY
        for report, age in zip(self.reports, self.age, strict=True):
            value = report.quantity(name)
            if value is None:
                continue
            r = self.limits.radius(name, age)
            low, high = max(low, value - r), min(high, value + r)
        return low, high


def overlap_disc(a: Disc, b: Disc) -> Disc | None:
    """Smallest disc around the overlap, when it is smaller than both."""
    distance = math.hypot(b[1] - a[1], b[2] - a[2])
    if distance <= abs(a[0] - b[0]) or distance >= a[0] + b[0]:
        return None  # one inside the other, or they do not meet
    along = (distance**2 + a[0] ** 2 - b[0] ** 2) / (2 * distance)
    if not 0.0 < along < distance:
        return None  # the smaller disc is already the smallest one
    half = math.sqrt(max(0.0, a[0] ** 2 - along**2))
    u = along / distance
    return (half, a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2]))


def known(
    reports: tuple[Report, ...], limits: Limits, start: float, end: float
) -> Known:
    """Set that holds the vehicle at every instant from start to end."""
    ages = tuple(max(abs(start - r.tau), abs(end - r.tau)) for r in reports)
    middle, half = (start + end) / 2, (end - start) / 2
    error, rate = limits.position_error_m, limits.horizontal_rate_mps
    slack = limits.clock_error_s
    groups: list[list[Disc]] = []
    for report, age in zip(reports, ages, strict=True):
        discs = [(error + rate * (age + slack), report.east, report.north)]
        if (
            report.velocity is not None
            and limits.velocity_error_mps is not None
            and limits.acceleration_mps2 is not None
        ):
            ve, vn = report.velocity
            step = middle - report.tau
            discs.append(
                (
                    error
                    + limits.velocity_error_mps * age
                    + rate * slack
                    + 0.5 * limits.acceleration_mps2 * (age + slack) ** 2
                    + math.hypot(ve, vn) * half,
                    report.east + ve * step,
                    report.north + vn * step,
                )
            )
        groups.append(discs)
    every = [d for g in groups for d in g]
    if len(groups) == 2:
        for a in groups[0]:
            for b in groups[1]:
                both = overlap_disc(a, b)
                if both is not None:
                    every.append(both)
    every.sort()
    return Known(tuple(every), reports, ages, limits)


def clash(a: Report, b: Report, limits: Limits) -> bool:
    """Tell whether no motion within the limits gives both reports."""
    span = abs(a.tau - b.tau) + 2 * limits.clock_error_s
    if math.hypot(a.east - b.east, a.north - b.north) > (
        2 * limits.position_error_m + limits.horizontal_rate_mps * span
    ):
        return True
    if abs(a.altitude - b.altitude) > (
        2 * limits.altitude_error_m + limits.vertical_rate_mps * span
    ):
        return True
    for name, limit in limits.signals.items():
        x, y = a.signals.get(name), b.signals.get(name)
        if x is None or y is None:
            continue
        if abs(x - y) > 2 * limit.error + limit.rate_per_s * span:
            return True
    return False


class _Drift:
    """Finds in constant time that a value changed faster than its rate.

    A value rose too much since an earlier report when ``value - rate *
    time`` grew more than the errors allow. So it is enough to keep the
    smallest one in memory, and the same for ``-value - rate * time``.
    """

    def __init__(self, limit: SignalLimits, slack_s: float) -> None:
        self.rate = limit.rate_per_s
        self.allowed = 2 * limit.error + 2 * limit.rate_per_s * slack_s
        self._smallest: tuple[deque[tuple[float, float]], ...] = (
            deque(),
            deque(),
        )

    def add(self, tau: float, value: float, oldest: float) -> bool:
        """Add a value; tells whether it clashes with an earlier one."""
        clashes = False
        for signed, kept in zip((value, -value), self._smallest, strict=True):
            level = signed - self.rate * tau
            while kept and kept[0][0] < oldest:
                kept.popleft()
            if kept and kept[0][0] < tau:
                clashes = clashes or level - kept[0][1] > self.allowed
            # Levels rise from the oldest to the newest one kept. A value
            # with a newer and smaller one after it can never matter.
            later = []
            while kept and kept[-1][0] > tau:
                later.append(kept.pop())
            if not later or later[-1][1] > level:
                while kept and kept[-1][1] >= level:
                    kept.pop()
                kept.append((tau, level))
            kept.extend(reversed(later))
        return clashes


class History:
    """Reports of one vehicle, in order of measurement.

    ``alarm_until`` is when the envelope alarm ends: while two reports of
    the last ``memory_s`` cannot both be right, an assumption failed.
    """

    def __init__(self, limits: Limits, memory_s: float = 60.0) -> None:
        self.limits = limits
        self.memory_s = memory_s
        self.taus: list[float] = []
        self.reports: list[Report] = []
        self.alarm_until = -math.inf
        self._excess: list[float] = []
        self._first, self._total = 0, 0.0
        altitude = SignalLimits(
            limits.altitude_error_m, limits.vertical_rate_mps
        )
        self._drift = {
            name: _Drift(limit, limits.clock_error_s)
            for name, limit in {ALTITUDE: altitude, **limits.signals}.items()
        }

    def add(self, report: Report) -> tuple[float, float] | None:
        """Add a report; return the open stretch in which it matters.

        None when the same measurement came before.
        """
        i = bisect.bisect_right(self.taus, report.tau)
        if i and self.taus[i - 1] == report.tau:
            return None
        self.taus.insert(i, report.tau)
        self.reports.insert(i, report)
        self._watch(i)
        before = self.taus[i - 1] if i else -math.inf
        after = self.taus[i + 1] if i + 1 < len(self.taus) else math.inf
        return before, after

    def _watch(self, i: int) -> None:
        """Look for a report that clashes with report ``i``.

        Usually nothing has to be compared. The altitude and the signals
        have a test of their own. For the position, the way between two
        reports is never longer than the sum of the ways between
        neighbours; while the parts that the largest rate does not explain
        add up to less than the errors allow, no pair can clash.
        """
        new, limits = self.reports[i], self.limits
        newest = i + 1 == len(self.reports)
        self._excess.insert(i, self._unexplained(i) if i else 0.0)
        if not newest:
            self._excess[i + 1] = self._unexplained(i + 1)
        oldest = self.taus[-1] - self.memory_s
        first = bisect.bisect_left(self.taus, oldest)
        if newest and not any(self._excess[self._first : first]):
            self._total += self._excess[i]
        else:
            self._total = math.fsum(self._excess[first:])
        self._first = first
        if i < first:
            return  # too old to be compared
        suspect = self._total > 2 * limits.position_error_m
        for name, drift in self._drift.items():
            value = new.quantity(name)
            if value is not None:
                suspect = drift.add(new.tau, value, oldest) or suspect
        # Those tests are for the newest report. A late one is compared
        # with the few reports after it, and with all when the rates do not
        # explain its change from the one before, which clashed with none.
        if not newest:
            suspect = (
                suspect
                or (i > first and self._jumps(self.reports[i - 1], new))
                or any(clash(new, r, limits) for r in self.reports[i + 1 :])
            )
        if not suspect:
            return
        for old in reversed(self.reports[first:]):
            if old is not new and clash(old, new, limits):
                last = min(old.tau, new.tau)
                self.alarm_until = max(self.alarm_until, last + self.memory_s)
                return

    def _jumps(self, before: Report, new: Report) -> bool:
        span = new.tau - before.tau
        for name, drift in self._drift.items():
            x, y = before.quantity(name), new.quantity(name)
            if x is None or y is None or abs(x - y) > drift.rate * span:
                return True
        return False

    def _unexplained(self, i: int) -> float:
        """Metres to the report before that the rate does not explain."""
        a, b = self.reports[i - 1], self.reports[i]
        way = math.hypot(a.east - b.east, a.north - b.north)
        return max(
            0.0, way - self.limits.horizontal_rate_mps * (b.tau - a.tau)
        )

    def select(self, start: float, end: float) -> tuple[Report, ...]:
        """Last measurement before the end, first one after the start."""
        i = bisect.bisect_right(self.taus, end) - 1
        j = bisect.bisect_left(self.taus, start)
        chosen = []
        if i >= 0:
            chosen.append(self.reports[i])
        if j < len(self.taus) and j != i:
            chosen.append(self.reports[j])
        return tuple(chosen)

    def within(self, start: float, end: float) -> list[float]:
        """Instants measured from start to end."""
        i = bisect.bisect_left(self.taus, start)
        j = bisect.bisect_right(self.taus, end)
        return self.taus[i:j]
