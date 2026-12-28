"""Verdicts of timed formulas from those of their conditions (ADR 0012).

Each part has two readings that change with time. ``verdict`` is about
the whole mission. ``now`` is about the last cell that ended, and None
when the part asks for nothing at that moment.
"""

from __future__ import annotations

import bisect
import math

from ..mission.objectives import Always, Eventually, Respond
from .cells import SAME_S, Cells
from .state import FAILS, HOLDS, UNKNOWN
from .tracks import Reader, Reason, Track


class Part:
    """One timed formula."""

    def __init__(
        self,
        formula: Always | Eventually | Respond,
        cells: Cells,
        *,
        foresee: bool = True,
    ) -> None:
        self.formula, self.cells, self.foresee = formula, cells, foresee
        self.window = cells.of(formula.window)
        self.inside = frozenset(self.window)
        self.verdict = UNKNOWN
        self.failures: set[int] = set()
        self.vehicles: tuple[str, ...] = ()
        """Vehicles that the part is about."""

    def update(self, closed: int) -> None:
        """Take in the news of the conditions."""
        raise NotImplementedError

    def now(self, j: int) -> int | None:
        """Verdict that the part has at cell ``j``, the last one ended."""
        raise NotImplementedError

    def why(self, j: int) -> Reason:
        """Tell why :meth:`now` is unknown at cell ``j``."""
        raise NotImplementedError


class AlwaysPart(Part):
    """The condition holds at every instant of the window."""

    def __init__(
        self,
        formula: Always,
        track: Track,
        cells: Cells,
        *,
        foresee: bool = True,
    ) -> None:
        super().__init__(formula, cells, foresee=foresee)
        self.track, self.vehicles = track, track.vehicles
        self._reader = Reader(track)
        self._confirmed = 0

    def update(self, closed: int) -> None:
        """Take in the news of the condition."""
        for j in self._reader.take(closed):
            if j in self.inside and self.track.seen(j, FAILS):
                self.failures.add(j)
                self.verdict = FAILS
        if self.verdict == FAILS:
            return
        i, window, verdicts = self._confirmed, self.window, self.track.verdicts
        while (
            i < len(window)
            and window[i] < closed
            and verdicts[window[i]] == HOLDS
        ):
            i += 1
        self._confirmed = i
        if i == len(window):
            self.verdict = HOLDS

    def now(self, j: int) -> int | None:
        """Verdict of the cell, None outside the window."""
        if j not in self.inside:
            return None
        return FAILS if j in self.failures else self.track.verdicts[j]

    def why(self, j: int) -> Reason:
        """Tell why the cell is unknown."""
        return self.track.why(j)


class EventuallyPart(Part):
    """The condition holds at some instant of the window."""

    def __init__(
        self,
        formula: Eventually,
        track: Track,
        cells: Cells,
        *,
        foresee: bool = True,
    ) -> None:
        super().__init__(formula, cells, foresee=foresee)
        self.track, self.vehicles = track, track.vehicles
        self._reader = Reader(track)
        self._failed = 0

    def update(self, closed: int) -> None:
        """Take in the news of the condition."""
        if self.verdict:
            return
        window, verdicts = self.window, self.track.verdicts
        for j in self._reader.take(closed):
            if j in self.inside and self.track.seen(j, HOLDS):
                self.verdict = HOLDS
                return
        i = self._failed
        while (
            i < len(window)
            and window[i] < closed
            and verdicts[window[i]] == FAILS
        ):
            i += 1
        self._failed = i
        if i == len(window):
            self.verdict = FAILS
        elif self.foresee and window[i] >= closed:
            # Every cell so far failed. Too far to arrive in the time left?
            edges = self.cells.edges
            start, end = edges[window[i]], edges[window[-1] + 1]
            if self.track.over(start, end) == FAILS:
                self.verdict = FAILS

    def now(self, j: int) -> int | None:
        """Verdict once there is one, None while there is still time."""
        if self.verdict or (self.window and j >= self.window[-1]):
            return self.verdict
        return None

    def why(self, j: int) -> Reason:
        """Tell why it is not known whether the place was reached."""
        return min(
            (
                self.track.why(i)
                for i in self.window
                if i <= j and not self.track.verdicts[i]
            ),
            default=Reason.NEAR_LIMIT,
        )


class RespondPart(Part):
    """Whenever the trigger holds, the response follows in time."""

    def __init__(
        self,
        formula: Respond,
        trigger: Track,
        response: Track,
        cells: Cells,
        *,
        foresee: bool = True,
    ) -> None:
        super().__init__(formula, cells, foresee=foresee)
        self.within_s = formula.within_s
        self.trigger, self.response = trigger, response
        self.vehicles = trigger.vehicles + response.vehicles
        self.answers: dict[int, int] = {}
        self._triggers = Reader(trigger)
        self._responses = Reader(response)
        self._open = dict.fromkeys(self.window)
        self._skip = list(range(len(cells) + 1))
        # First instant of each cell at which a response was surely asked.
        self._asked: dict[int, float] = {}
        self._waiting: list[int] = []
        self._behind: dict[int, list[int]] = {}

    def update(self, closed: int) -> None:
        """Take in the news of both conditions."""
        for j in self._triggers.take(closed):
            if j in self._open:
                self._trigger(j)
        again = False
        for k in self._responses.take(closed):
            verdict = self.response.verdicts[k]
            if verdict == FAILS:
                if k in self._behind:
                    self._waiting += self._behind.pop(k)
                    again = True
            else:
                self._answered(k, verdict)
        if again:
            self._waiting.sort()
        self._look_for_lost(closed)
        if not self._open and self.verdict != FAILS:
            self.verdict = HOLDS

    def _trigger(self, j: int) -> None:
        if self.trigger.verdicts[j] == FAILS:
            self._settle(j, HOLDS)
            return
        if self.trigger.verdicts[j] == HOLDS:
            asked = self.cells.edges[j] + SAME_S
        else:
            found = self.trigger.instants.get(j, {}).items()
            asked = min((t for t, v in found if v == HOLDS), default=math.inf)
        if asked < self._asked.get(j, math.inf):
            if j not in self._asked:
                bisect.insort(self._waiting, j)
            self._asked[j] = asked

    def _look_for_lost(self, closed: int) -> None:
        """Find the questions that got no answer in time.

        Cells wait in order. One whose answer may still come stops the
        search, because the later ones have more time. One that depends
        on an unknown cell of the past waits behind that cell.
        """
        edges, i = self.cells.edges, 0
        while i < len(self._waiting):
            j = self._waiting[i]
            if j not in self._open:
                del self._waiting[i]
                continue
            limit = self._asked[j] + self.within_s
            stop = self._not_failed(j)
            if edges[stop] >= limit or (
                stop >= closed
                and self.foresee
                and self.response.over(edges[stop], limit) == FAILS
            ):
                self._settle(j, FAILS)
                del self._waiting[i]
            elif stop < closed:
                self._behind.setdefault(stop, []).append(j)
                del self._waiting[i]
            else:
                return

    def now(self, j: int) -> int | None:
        """Verdict of the instants whose time to answer ends in the cell."""
        k = self.due(j)
        return self.answers.get(k, UNKNOWN) if k in self.inside else None

    def why(self, j: int) -> Reason:
        """Tell why it is not known whether the answer came."""
        k = self.due(j)
        found = {
            self.response.why(i)
            for i in range(k, j + 1)
            if not self.response.verdicts[i]
        }
        if not self.trigger.verdicts[k]:
            found.add(self.trigger.why(k))
        return min(found, default=Reason.NEAR_LIMIT)

    def due(self, j: int) -> int:
        """Cell with the instants whose deadline falls in cell ``j``."""
        middle = sum(self.cells.bounds(j)) / 2 - self.within_s
        return bisect.bisect_right(self.cells.edges, middle) - 1

    def deadline(self, k: int) -> int:
        """Cell in which the time to answer cell ``k`` ends."""
        middle = sum(self.cells.bounds(k)) / 2 + self.within_s
        return bisect.bisect_right(self.cells.edges, middle) - 1

    def _settle(self, j: int, verdict: int) -> None:
        self.answers[j] = verdict
        del self._open[j]
        if verdict == FAILS:
            self.failures.add(j)
            self.verdict = FAILS

    def _answered(self, k: int, verdict: int) -> None:
        """Close the questions that a sure response answers in time."""
        edges = self.cells.edges
        if verdict == HOLDS:
            last, first = k, edges[k] - self.within_s
        else:
            found = self.response.instants.get(k, {}).items()
            taus = [t for t, v in found if v == HOLDS]
            if not taus:
                return
            # The cell of the instant itself may ask again after it.
            last, first = k - 1, min(taus) - self.within_s
        j = last
        while j >= 0 and edges[j] >= first:
            if j in self._open:
                self._settle(j, HOLDS)
            j -= 1

    def _not_failed(self, j: int) -> int:
        """First cell from ``j`` on in which the response may hold."""
        skip, verdicts, n = self._skip, self.response.verdicts, len(self.cells)
        path = []
        while j < n and (skip[j] != j or verdicts[j] == FAILS):
            if skip[j] == j:
                skip[j] = j + 1
            path.append(j)
            j = skip[j]
        for i in path:
            skip[i] = j
        return j
