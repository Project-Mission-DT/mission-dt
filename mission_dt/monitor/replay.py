"""Judges a finished record under any link, by any method (ADR 0012).

The messages of the record go through a link configuration (ADR 0009),
and the monitor receives them at the times at which they would have
arrived. Its present verdict of each part is kept at every frame, so it
can be compared with what really happened.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from ..mission.geometry import LocalFrame
from ..mission.judge import judge_formula
from ..mission.motion import Motion, MotionError, Track
from ..mission.objectives import Eventually, vehicles_of
from ..mission.spec import MissionSpec
from ..record.format import TrueState
from ..record.received import Received
from .engine import Monitor, split
from .sets import Report
from .state import FAILS, HOLDS, UNKNOWN
from .tracks import Reason

NOTHING_ASKED = 2
"""Stands for None in the timeline of a part."""


def report_of(body: Mapping[str, Any], frame: LocalFrame, t0: float) -> Report:
    """Turn one telemetry message into a report.

    The velocity of the message is forward and to the right of the
    vehicle; the report has it to the east and to the north.
    """
    lat, lon, altitude = body["gps"]
    east, north = frame.to_local(lat, lon)
    ahead, right = body["vel"][:2]
    yaw = body["att"][2]
    return Report(
        tau=float(body["t_meas"]) - t0,
        seq=int(body["seq"]),
        east=east,
        north=north,
        altitude=float(altitude),
        velocity=(
            ahead * math.sin(yaw) + right * math.cos(yaw),
            ahead * math.cos(yaw) - right * math.sin(yaw),
        ),
        signals={"battery": float(body["vb"])},
    )


@dataclass(frozen=True)
class Timeline:
    """Present verdict of each part at the end of each cell.

    ``reasons`` has the seconds in which each objective was unknown, by
    reason, when the replay was asked to keep them.
    """

    edges: tuple[float, ...]
    parts: Mapping[str, tuple[bytes, ...]]
    monitor: Monitor
    reasons: Mapping[str, Mapping[Reason, float]] = field(default_factory=dict)

    def now(self, name: str, part: int, j: int) -> int | None:
        """Verdict that a part had when cell ``j`` ended."""
        value = self.parts[name][part][j] - 1
        return None if value == NOTHING_ASKED else value


def replay(
    messages: Iterable[Received],
    mission: MissionSpec,
    monitor: Monitor,
    t0: float,
    *,
    change: Callable[[str, Report], Report] | None = None,
    reasons: bool = False,
    watch: Callable[[Monitor, int], None] | None = None,
    wait_s: float = 5.0,
) -> Timeline:
    """Give the monitor every message at its time of arrival.

    ``change`` alters a report before the monitor sees it, for example to
    add the error of a receiver. ``watch`` is called when each cell ends.
    The monitor goes on for ``wait_s`` after the end, for messages that are
    late.
    """
    arrivals = sorted(messages, key=lambda m: m.t_arrival)
    cells, i = monitor.cells, 0
    n = cells.ended_by(mission.duration_s)
    readings: dict[str, list[bytearray]] = {
        name: [bytearray() for _ in parts]
        for name, parts in monitor.parts.items()
    }
    why: dict[str, dict[Reason, float]] = {}
    late = [mission.duration_s + wait_s]
    for j, now in enumerate(cells.edges[1 : n + 1] + late):
        new = []
        while i < len(arrivals) and arrivals[i].t_arrival - t0 <= now:
            message = arrivals[i]
            report = report_of(message.body, mission.frame, t0)
            if change is not None:
                report = change(message.vehicle, report)
            new.append((message.vehicle, report))
            i += 1
        monitor.frame(min(now, mission.duration_s), new)
        if j == n:
            break
        if watch is not None:
            watch(monitor, j)
        for name, parts in monitor.parts.items():
            for part, line in zip(parts, readings[name], strict=True):
                value = part.now(j)
                line.append((NOTHING_ASKED if value is None else value) + 1)
            reason = monitor.why(name) if reasons else None
            if reason is not None:
                seconds = why.setdefault(name, {})
                length = cells.edges[j + 1] - cells.edges[j]
                seconds[reason] = seconds.get(reason, 0.0) + length
    return Timeline(
        tuple(cells.edges[: n + 1]),
        {k: tuple(bytes(x) for x in v) for k, v in readings.items()},
        monitor,
        why,
    )


@dataclass(frozen=True)
class PartTruth:
    """What really happened with one part of an objective.

    ``broken`` holds the stretches in which a present verdict should be
    "violated"; for a deadline or a tolerance they are those in which the
    time to answer ends without an answer.
    """

    met: bool | None
    broken: tuple[tuple[float, float], ...]
    once: bool = False


def truth_of(
    mission: MissionSpec,
    states: Mapping[str, Sequence[TrueState]],
    t0: float,
) -> dict[str, tuple[PartTruth, ...]] | None:
    """Judge every part on the true motion, None if a state is missing."""
    try:
        tracks = {
            v: Track.of(v, states.get(v, ()), mission.frame, t0)
            for v in mission.vehicles
        }
        motion = Motion(tracks.values())
        found = {}
        for name, objective in mission.objectives.items():
            parts = []
            for formula in split(objective.formula):
                part = Motion(tracks[v] for v in vehicles_of(formula))
                part.end, part.domain = motion.end, motion.domain
                truth = judge_formula(name, formula, part)
                parts.append(
                    PartTruth(
                        truth.met,
                        tuple(
                            (
                                v.known_s,
                                math.inf
                                if isinstance(formula, Eventually)
                                else v.known_s + v.duration_s,
                            )
                            for v in truth.violations
                        ),
                        isinstance(formula, Eventually),
                    )
                )
            found[name] = tuple(parts)
    except MotionError:
        return None
    return found


@dataclass
class Score:
    """Seconds of one objective, by present verdict and by the truth.

    A frame counts as violated when a part is broken somewhere in it.
    ``false_calm_s`` is the violated time shown as satisfied and
    ``false_alarm_s`` the time shown as violated with nothing broken.
    """

    asked_s: float = 0.0
    unknown_s: float = 0.0
    violated_s: float = 0.0
    told_s: float = 0.0
    false_calm_s: float = 0.0
    false_alarm_s: float = 0.0

    def add(self, other: Score) -> None:
        """Add the seconds of another score."""
        for name in self.__dataclass_fields__:
            setattr(self, name, getattr(self, name) + getattr(other, name))


def _broken_cells(
    truth: PartTruth, edges: Sequence[float], line: bytes
) -> set[int]:
    cells: set[int] = set()
    for start, end in truth.broken:
        cells.update(
            j
            for j in range(len(line))
            if edges[j] < end and edges[j + 1] > start
        )
    if truth.once and truth.met is False:
        # A deadline seen as lost before it ends is not a false alarm.
        cells.update(j for j, v in enumerate(line) if v - 1 == FAILS)
    return cells


def score(
    timeline: Timeline,
    truth: Mapping[str, tuple[PartTruth, ...]],
    start_s: float = 0.0,
    end_s: float = math.inf,
) -> dict[str, Score]:
    """Compare the present verdicts with the truth, by objective.

    Only the cells that end inside the stretch given are counted.
    """
    edges, result = timeline.edges, {}
    for name, lines in timeline.parts.items():
        broken: set[int] = set()
        for part, line in zip(truth[name], lines, strict=True):
            broken |= _broken_cells(part, edges, line)
        total = Score()
        for j in range(len(edges) - 1):
            if not start_s < edges[j + 1] <= end_s:
                continue
            values = [line[j] - 1 for line in lines]
            asked = [v for v in values if v != NOTHING_ASKED]
            if not asked:
                continue
            verdict, length = min(asked), edges[j + 1] - edges[j]
            total.asked_s += length
            if verdict == UNKNOWN:
                total.unknown_s += length
            if j in broken:
                total.violated_s += length
                if verdict == FAILS:
                    total.told_s += length
                elif verdict == HOLDS:
                    total.false_calm_s += length
            elif verdict == FAILS:
                total.false_alarm_s += length
        result[name] = total
    return result


def wrong_verdicts(
    timeline: Timeline, truth: Mapping[str, tuple[PartTruth, ...]]
) -> list[str]:
    """Every definite verdict that the truth contradicts, in words.

    Checks the verdict of each part over the whole mission and each of
    its present verdicts. Theorem T1 says that the list is empty for the
    twin while the assumptions hold.
    """
    edges, found = timeline.edges, []
    for name, lines in timeline.parts.items():
        for i, (part, line) in enumerate(zip(truth[name], lines, strict=True)):
            final = timeline.monitor.parts[name][i].verdict
            if final and part.met is not None and (final == HOLDS) != part.met:
                found.append(f"{name}[{i}]: mission {final}, truth {part.met}")
            broken = _broken_cells(part, edges, line)
            for j, value in enumerate(line):
                verdict = value - 1
                if (verdict == HOLDS and _inside(part, edges, j)) or (
                    verdict == FAILS and j not in broken
                ):
                    found.append(
                        f"{name}[{i}]: {verdict} at {edges[j + 1]:.3f} s"
                    )
    return found


def _inside(truth: PartTruth, edges: Sequence[float], j: int) -> bool:
    """Tell whether the cell has a broken instant."""
    return any(s < edges[j + 1] and e > edges[j] for s, e in truth.broken)
