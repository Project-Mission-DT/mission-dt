"""Verdicts of conditions, cell by cell (ADR 0012).

A definite verdict of a cell is never withdrawn. A cell that stays
unknown is judged again when a report changes what is known about it, and
each instant of measurement inside it is judged too: the sets are
smallest there, so a short violation can still be confirmed.

Each track keeps a log of the cells with news. Whoever uses the track
remembers how far it has read.
"""

from __future__ import annotations

import bisect
import enum
import heapq
from collections.abc import Callable, Iterable
from functools import partial

from ..mission.objectives import (
    Atom,
    Condition,
    ReachedBefore,
    vehicles_of,
)
from ..mission.spec import Limits
from .cells import Cells
from .sets import History, Known, Report, known
from .state import FAILS, HOLDS, UNKNOWN, atom_verdict, kleene

LONGEST_STRETCH = 64
"""Most cells that are judged at once."""


class Reason(enum.IntEnum):
    """Why a verdict is unknown; the first one that applies is given."""

    ALARM = 1
    NO_DATA = 2
    IN_PROGRESS = 3
    OLD_DATA = 4
    NEAR_LIMIT = 5


Build = Callable[[tuple[Report, ...], Limits, float, float], Known | None]
"""Makes the set of a vehicle over a stretch, or None when not known."""


class Fleet:
    """What is known about every vehicle, with a short memory of sets."""

    def __init__(
        self,
        limits: dict[str, Limits],
        build: Build = known,
        memory_s: float = 60.0,
    ) -> None:
        self.build = build
        self.histories = {
            name: History(limit, memory_s) for name, limit in limits.items()
        }
        self._sets: dict[
            tuple[str, float, float], tuple[tuple[Report, ...], Known | None]
        ] = {}

    def over(self, vehicle: str, start: float, end: float) -> Known | None:
        """Set that holds the vehicle from start to end, None if any."""
        history = self.histories[vehicle]
        reports = history.select(start, end)
        if not reports:
            return None
        key = (vehicle, start, end)
        kept = self._sets.get(key)
        if kept is not None and kept[0] == reports:
            return kept[1]
        found = self.build(reports, history.limits, start, end)
        self._sets[key] = (reports, found)
        return found

    def fresh(self, vehicle: str, start: float, end: float) -> Known | None:
        """Set that a report of this instant, at the last place, would give."""
        history = self.histories[vehicle]
        reports = history.select(start, end)
        if not reports:
            return None
        tau = reports[0].tau
        return known(reports[:1], history.limits, tau, tau)

    def forget(self) -> None:
        """Empty the memory of sets; called once a frame."""
        self._sets.clear()


class Reader:
    """Reads the log of a track, each cell only after it has ended."""

    def __init__(self, track: Track) -> None:
        self.track = track
        self._read = 0
        self._later: list[int] = []

    def take(self, closed: int) -> list[int]:
        """Cells with news among those that ended."""
        log, now = self.track.log, []
        for j in log[self._read :]:
            if j < closed:
                now.append(j)
            else:
                heapq.heappush(self._later, j)
        self._read = len(log)
        while self._later and self._later[0] < closed:
            now.append(heapq.heappop(self._later))
        return now


class Track:
    """Verdicts of a condition: one for each cell, and some instants."""

    def __init__(self, condition: Condition, cells: Cells) -> None:
        self.condition, self.cells = condition, cells
        self.vehicles = vehicles_of(condition)
        self.verdicts = [UNKNOWN] * len(cells)
        self.instants: dict[int, dict[float, int]] = {}
        self.log: list[int] = []

    def at(self, j: int, tau: float) -> int:
        """Verdict at an instant of cell ``j``."""
        verdict = self.verdicts[j]
        if verdict or j not in self.instants:
            return verdict
        return self.instants[j].get(tau, UNKNOWN)

    def seen(self, j: int, verdict: int) -> bool:
        """Tell whether the verdict was given in the cell or an instant."""
        return self.verdicts[j] == verdict or (
            j in self.instants and verdict in self.instants[j].values()
        )

    def over(self, start: float, end: float) -> int:
        """Verdict over any stretch of time, kept nowhere."""
        raise NotImplementedError

    def why(self, j: int) -> Reason:
        """Tell why cell ``j``, which has ended, is unknown."""
        raise NotImplementedError

    def _settle(self, j: int, verdict: int) -> None:
        self.verdicts[j] = verdict
        self.instants.pop(j, None)


class AtomTrack(Track):
    """Verdicts of an atomic condition, from the sets of its vehicles."""

    def __init__(
        self, atom: Atom, cells: Cells, fleet: Fleet, *, simple: bool = False
    ) -> None:
        super().__init__(atom, cells)
        self.atom, self.fleet, self.simple = atom, fleet, simple
        self.log_holds = False
        self.computed: dict[int, int] = {}
        self._open: list[int] = []  # ended and unknown, in order
        self._reasons: dict[int, Reason] = {}
        self.first_cell = self.first_instant = len(cells)
        self._ahead = 1 if simple else 8
        self._failed_until = 0

    @property
    def failed_until(self) -> int:
        """Number of cells from the start in which it fails for sure."""
        i, verdicts = self._failed_until, self.verdicts
        while i < len(verdicts) and verdicts[i] == FAILS:
            i += 1
        self._failed_until = i
        return i

    def over(self, start: float, end: float) -> int:
        """Verdict over any stretch of time, kept nowhere."""
        sets = {}
        for vehicle in self.vehicles:
            found = self.fleet.over(vehicle, start, end)
            if found is None:
                return UNKNOWN
            sets[vehicle] = found
        return atom_verdict(self.atom, sets)

    def close(self, j: int) -> None:
        """Judge a cell that has just ended.

        The sets also hold in the near future, so several cells are tried
        at once. What is true of the whole stretch is true of each cell.
        """
        if self.verdicts[j]:
            return
        last = min(j + self._ahead, len(self.cells))
        if last > j + 1:
            edges = self.cells.edges
            verdict = self.over(edges[j], edges[last])
            if verdict:
                for i in range(j, last):
                    if not self.verdicts[i]:
                        self._decide(i, verdict)
                self._ahead = min(2 * self._ahead, LONGEST_STRETCH)
                return
            self._ahead //= 2
        elif not self.simple:
            self._ahead = 2
        self._judge(j)
        if not self.verdicts[j]:
            self._open.append(j)

    def close_in_alarm(self, j: int) -> None:
        """Leave the cell unknown; keep apart what the reports would say."""
        if not self.verdicts[j]:
            self.computed[j] = self.over(*self.cells.bounds(j))

    def judge_again(self, start: float, end: float) -> None:
        """Judge the unknown cells with an instant between the two times."""
        if not self._open:
            return
        cells = self.cells.touching(start, end)
        first = bisect.bisect_left(self._open, cells.start)
        last = bisect.bisect_left(self._open, cells.stop)
        if first == last:
            return
        for j in self._open[first:last]:
            self._judge(j)
        self._open[first:last] = [
            j for j in self._open[first:last] if not self.verdicts[j]
        ]

    def withdraw(self, closed: int) -> None:
        """Forget the verdicts given in advance to cells not yet ended."""
        for i in range(closed, min(closed + LONGEST_STRETCH, len(self.cells))):
            self.verdicts[i] = UNKNOWN

    def why(self, j: int) -> Reason:
        """Tell why cell ``j``, which has ended, is unknown."""
        if j in self.computed:
            return Reason.ALARM
        if j not in self._reasons:
            self._reasons[j] = self._reason(*self.cells.bounds(j))
        return self._reasons[j]

    def _reason(self, start: float, end: float) -> Reason:
        sets = {}
        for vehicle in self.vehicles:
            fresh = self.fleet.fresh(vehicle, start, end)
            if fresh is None:
                return Reason.NO_DATA
            sets[vehicle] = fresh
        if atom_verdict(self.atom, sets):
            return Reason.OLD_DATA
        return Reason.NEAR_LIMIT

    def _judge(self, j: int) -> None:
        self._reasons.pop(j, None)
        start, end = self.cells.bounds(j)
        verdict = self.over(start, end)
        if verdict:
            self._decide(j, verdict)
        elif not self.simple:
            self._judge_instants(j, start, end)

    def _decide(self, j: int, verdict: int) -> None:
        self._settle(j, verdict)
        if verdict == HOLDS:
            self.first_cell = min(self.first_cell, j)
        if verdict == FAILS or self.log_holds:
            self.log.append(j)

    def _judge_instants(self, j: int, start: float, end: float) -> None:
        news = False
        for vehicle in self.vehicles:
            for tau in self.fleet.histories[vehicle].within(start, end):
                kept = self.instants.setdefault(j, {})
                if kept.get(tau):
                    continue
                kept[tau] = verdict = self.over(tau, tau)
                if verdict == HOLDS:
                    self.first_instant = min(self.first_instant, j)
                news = news or verdict != UNKNOWN
        if news:
            self.log.append(j)


class BeforeTrack(Track):
    """Verdicts of "was in the region before the event" (D152).

    An arrival proved at an instant of measurement counts from the next
    cell on: part of its own cell comes before it.
    """

    def __init__(
        self,
        condition: ReachedBefore,
        cells: Cells,
        place: AtomTrack,
        event: AtomTrack,
    ) -> None:
        super().__init__(condition, cells)
        self.place, self.event = place, event
        self._from = 0
        self._state: tuple[int, ...] = ()

    def over(self, start: float, end: float) -> int:
        """Nothing is claimed about the future."""
        return UNKNOWN

    def update(self, closed: int) -> None:
        """Judge every open cell that ended, when something changed."""
        place, event = self.place, self.event
        never, quiet = place.failed_until, event.failed_until
        happened = min(event.first_cell, event.first_instant)
        state = (
            *(never, quiet, happened),
            *(place.first_cell, place.first_instant, closed),
        )
        if state == self._state:
            return
        self._state = state
        for j in range(self._from, closed):
            if self.verdicts[j]:
                continue
            verdict = UNKNOWN
            if (place.first_cell <= j and quiet >= place.first_cell) or (
                place.first_instant < j and quiet > place.first_instant
            ):
                verdict = HOLDS
            elif never > j or (happened <= j and never > happened):
                verdict = FAILS
            if verdict:
                self._settle(j, verdict)
                self.log.append(j)
        while self._from < closed and self.verdicts[self._from]:
            self._from += 1

    def why(self, j: int) -> Reason:
        """Tell why cell ``j``, which has ended, is unknown."""
        return _first_reason((self.place, self.event), j)


class CombinedTrack(Track):
    """Verdicts of a condition made of others."""

    def __init__(
        self, condition: Condition, cells: Cells, parts: dict[Condition, Track]
    ) -> None:
        super().__init__(condition, cells)
        self.parts = parts
        self._readers = [Reader(part) for part in parts.values()]
        for part in parts.values():
            if isinstance(part, AtomTrack):
                part.log_holds = True

    def over(self, start: float, end: float) -> int:
        """Verdict over any stretch of time, kept nowhere."""
        return kleene(
            self.condition, lambda leaf: self.parts[leaf].over(start, end)
        )

    def update(self, closed: int) -> None:
        """Judge the cells with news."""
        for j in sorted({j for r in self._readers for j in r.take(closed)}):
            self._judge(j)

    def why(self, j: int) -> Reason:
        """Tell why cell ``j``, which has ended, is unknown."""
        return _first_reason(self.parts.values(), j)

    def _at(self, j: int, tau: float, leaf: Condition) -> int:
        return self.parts[leaf].at(j, tau)

    def _judge(self, j: int) -> None:
        if self.verdicts[j]:
            return
        verdict = kleene(
            self.condition, lambda leaf: self.parts[leaf].verdicts[j]
        )
        if verdict:
            self._settle(j, verdict)
            self.log.append(j)
            return
        news = False
        kept = self.instants.setdefault(j, {})
        for tau in {
            tau
            for part in self.parts.values()
            for tau in part.instants.get(j, ())
        }:
            if kept.get(tau):
                continue
            kept[tau] = kleene(self.condition, partial(self._at, j, tau))
            news = news or kept[tau] != UNKNOWN
        if news:
            self.log.append(j)


def _first_reason(tracks: Iterable[Track], j: int) -> Reason:
    return min(
        (t.why(j) for t in tracks if not t.verdicts[j]),
        default=Reason.NEAR_LIMIT,
    )
