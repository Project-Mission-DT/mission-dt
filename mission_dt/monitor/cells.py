"""Division of the mission time into cells (ADR 0012).

A cell is one frame of the twin, cut where the window of an objective
starts or ends, so each cell is either in a window or out of it.
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Iterable

from ..mission.objectives import TimeWindow

FRAME_S = 0.125
SAME_S = 1e-9
"""Two instants closer than this are the same."""


class Cells:
    """Cells from the start of the mission to ``end_s``."""

    def __init__(
        self, end_s: float, cuts: Iterable[float], frame_s: float = FRAME_S
    ) -> None:
        if not end_s > 0 or not frame_s > 0:
            raise ValueError("the end and the frame must be above zero")
        n = math.ceil(end_s / frame_s - SAME_S)
        edges = sorted(
            [i * frame_s for i in range(n)]
            + [end_s]
            + [c for c in cuts if 0 < c < end_s]
        )
        self.edges = [edges[0]]
        for edge in edges[1:]:
            if edge - self.edges[-1] > SAME_S:
                self.edges.append(edge)

    def __len__(self) -> int:
        return len(self.edges) - 1

    def bounds(self, j: int) -> tuple[float, float]:
        """Start and end of cell ``j``."""
        return self.edges[j], self.edges[j + 1]

    def ended_by(self, now: float) -> int:
        """Return the number of cells that ended by ``now``."""
        return max(0, bisect.bisect_right(self.edges, now + SAME_S) - 1)

    def of(self, window: TimeWindow) -> list[int]:
        """Cells of a window, in order."""
        found: list[int] = []
        for start, end in window.intervals:
            first = bisect.bisect_left(self.edges, start - SAME_S)
            last = bisect.bisect_left(self.edges, end - SAME_S)
            found.extend(range(first, min(last, len(self))))
        return found

    def touching(self, start: float, end: float) -> range:
        """Cells with an instant strictly between start and end."""
        return range(
            max(0, bisect.bisect_right(self.edges, start) - 1),
            min(len(self), bisect.bisect_left(self.edges, end)),
        )
