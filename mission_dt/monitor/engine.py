"""The monitor: verdicts of a mission from the reports received (ADR 0012).

At each frame the monitor takes in the new reports, judges the cells that
have just ended and judges again the older ones that a report changes.
It needs no clock and no network: the caller gives the time and the
reports, live or from a record.
"""

from __future__ import annotations

import itertools
from collections.abc import Iterable, Iterator
from dataclasses import dataclass

from ..mission.objectives import (
    AllOf,
    Always,
    And,
    Atom,
    Condition,
    CountAtLeast,
    Eventually,
    Inside,
    Not,
    Or,
    ReachedBefore,
    Respond,
    Timed,
)
from ..mission.spec import MissionSpec
from .cells import FRAME_S, Cells
from .parts import AlwaysPart, EventuallyPart, Part, RespondPart
from .sets import Report, known
from .state import FAILS, HOLDS, UNKNOWN
from .tracks import (
    AtomTrack,
    BeforeTrack,
    Build,
    CombinedTrack,
    Fleet,
    Reason,
    Track,
)

ALARM_MEMORY_S = 60.0


def split(formula: Timed) -> Iterator[Always | Eventually | Respond]:
    """Yield independent parts: the formula holds when all of them do."""
    match formula:
        case AllOf(parts):
            for part in parts:
                yield from split(part)
        case Always(window, And(parts)):
            for condition in parts:
                yield from split(Always(window, condition))
        case _:
            yield formula


def leaves(condition: Condition) -> Iterator[Atom | ReachedBefore]:
    """Yield what a condition is made of."""
    match condition:
        case Not(part):
            yield from leaves(part)
        case And(parts) | Or(parts) | CountAtLeast(_, parts):
            for item in parts:
                yield from leaves(item)
        case _:
            yield condition


@dataclass(frozen=True)
class SoFar:
    """Reading of an objective from its start until the present.

    ``confirmed_until`` is the last instant up to which nothing is open,
    and ``unknown_s`` the total time that is not known.
    """

    verdict: int
    confirmed_until: float
    unknown_s: float


class Monitor:
    """Three-valued verdicts of every objective, frame by frame.

    ``build`` turns the reports of a vehicle into the set of places where
    it can be. ``simple`` leaves out what only sound sets allow: instants
    of measurement, verdicts in advance and deadlines lost beforehand. The
    methods that the experiments compare use both (``methods.py``).
    """

    def __init__(
        self,
        mission: MissionSpec,
        *,
        frame_s: float = FRAME_S,
        build: Build = known,
        simple: bool = False,
        judge_again: bool = True,
        alarm_memory_s: float = ALARM_MEMORY_S,
    ) -> None:
        self.mission, self.simple = mission, simple
        self.judge_again = judge_again
        self.fleet = Fleet(
            {name: v.limits for name, v in mission.vehicles.items()},
            build,
            alarm_memory_s,
        )
        formulas = {
            name: tuple(split(objective.formula))
            for name, objective in mission.objectives.items()
        }
        self.cells = _cells(mission, formulas.values(), frame_s)
        self.closed = 0
        self.atoms: dict[Condition, AtomTrack] = {}
        self.befores: dict[Condition, BeforeTrack] = {}
        self.combined: dict[Condition, CombinedTrack] = {}
        self.parts: dict[str, tuple[Part, ...]] = {
            name: tuple(self._part(f) for f in found)
            for name, found in formulas.items()
        }
        self._by_vehicle: dict[str, list[AtomTrack]] = {
            v: [t for t in self.atoms.values() if v in t.vehicles]
            for v in mission.vehicles
        }
        self.alarmed: frozenset[str] = frozenset()
        self.doubtful: dict[str, list[tuple[float, float]]] = {}

    # ------------------------------------------------------ each frame
    def frame(
        self, now: float, reports: Iterable[tuple[str, Report]] = ()
    ) -> None:
        """Take in the reports and judge every cell that ended by ``now``.

        Times are seconds from the start of the mission.
        """
        self.fleet.forget()
        stretches: dict[str, list[tuple[float, float]]] = {}
        for vehicle, report in reports:
            stretch = self.fleet.histories[vehicle].add(report)
            if stretch is not None:
                stretches.setdefault(vehicle, []).append(stretch)
        self._alarm(now)
        if self.judge_again:
            for vehicle, found in stretches.items():
                for track in self._by_vehicle[vehicle]:
                    if self.alarmed.isdisjoint(track.vehicles):
                        for start, end in found:
                            track.judge_again(start, end)
        first, self.closed = self.closed, self.cells.ended_by(now)
        for j in range(first, self.closed):
            for track in self.atoms.values():
                if self.alarmed.isdisjoint(track.vehicles):
                    track.close(j)
                else:
                    track.close_in_alarm(j)
        for before in self.befores.values():
            before.update(self.closed)
        for combined in self.combined.values():
            combined.update(self.closed)
        for part in itertools.chain.from_iterable(self.parts.values()):
            part.update(self.closed)

    def _alarm(self, now: float) -> None:
        """Open the sets of the vehicles whose reports contradict."""
        alarmed = frozenset(
            v for v, h in self.fleet.histories.items() if h.alarm_until > now
        )
        for vehicle in alarmed - self.alarmed:
            memory = self.fleet.histories[vehicle].memory_s
            self.doubtful.setdefault(vehicle, []).append((now - memory, now))
            for track in self._by_vehicle[vehicle]:
                track.withdraw(self.closed)
        self.alarmed = alarmed

    # -------------------------------------------------------- readings
    def verdict(self, name: str) -> int:
        """Verdict of an objective over the whole mission."""
        return min(part.verdict for part in self.parts[name])

    def now(self, name: str) -> int | None:
        """Verdict at present; None when nothing is asked at this moment.

        For a condition with a deadline or a tolerance, it is about the
        instants whose time to answer ends now (D189).
        """
        if not self.closed:
            return None
        found = (part.now(self.closed - 1) for part in self.parts[name])
        return min((v for v in found if v is not None), default=None)

    def why(self, name: str) -> Reason | None:
        """Tell why the present verdict is unknown, None when it is not."""
        if self.now(name) != UNKNOWN:
            return None
        j = self.closed - 1
        return min(p.why(j) for p in self.parts[name] if p.now(j) == UNKNOWN)

    def so_far(self, name: str) -> SoFar:
        """Verdict from the start of the objective until now."""
        verdict, unknown_s = HOLDS, 0.0
        end = self.cells.edges[self.closed]
        confirmed = end
        for part in self.parts[name]:
            if part.verdict == FAILS:
                verdict = FAILS
            for j in part.window:
                if j >= self.closed:
                    break
                reading = _settled(part, j, self.closed)
                if reading == UNKNOWN:
                    start, stop = self.cells.bounds(j)
                    unknown_s += stop - start
                    confirmed = min(confirmed, start)
        if verdict == HOLDS and unknown_s:
            verdict = UNKNOWN
        return SoFar(verdict, confirmed, unknown_s)

    def guaranteed(self, name: str) -> bool:
        """Tell whether no alarm touched the time that the verdict covers."""
        for part in self.parts[name]:
            spans = [
                s for v in _vehicles(part) for s in self.doubtful.get(v, ())
            ]
            edges = self.cells.edges
            if any(
                start <= edges[j + 1] and edges[j] <= end
                for start, end in spans
                for j in part.window
            ):
                return False
        return True

    # ---------------------------------------------------- construction
    def _part(self, formula: Always | Eventually | Respond) -> Part:
        foresee = not self.simple
        match formula:
            case Always():
                track = self._track(formula.condition)
                return AlwaysPart(formula, track, self.cells, foresee=foresee)
            case Eventually():
                track = self._track(formula.condition)
                self._log_all(track)
                return EventuallyPart(
                    formula, track, self.cells, foresee=foresee
                )
            case Respond():
                trigger = self._track(formula.trigger)
                response = self._track(formula.response)
                self._log_all(trigger)
                self._log_all(response)
                return RespondPart(
                    formula, trigger, response, self.cells, foresee=foresee
                )

    @staticmethod
    def _log_all(track: Track) -> None:
        if isinstance(track, AtomTrack):
            track.log_holds = True

    def _atom(self, atom: Atom) -> AtomTrack:
        if atom not in self.atoms:
            self.atoms[atom] = AtomTrack(
                atom, self.cells, self.fleet, simple=self.simple
            )
        return self.atoms[atom]

    def _track(self, condition: Condition) -> Track:
        match condition:
            case ReachedBefore(vehicle, region, event):
                if condition not in self.befores:
                    self.befores[condition] = BeforeTrack(
                        condition,
                        self.cells,
                        self._atom(Inside(vehicle, region)),
                        self._atom(event),
                    )
                return self.befores[condition]
            case Not() | And() | Or() | CountAtLeast():
                if condition not in self.combined:
                    self.combined[condition] = CombinedTrack(
                        condition,
                        self.cells,
                        {
                            leaf: self._track(leaf)
                            for leaf in leaves(condition)
                        },
                    )
                return self.combined[condition]
            case _:
                return self._atom(condition)


def _cells(
    mission: MissionSpec,
    formulas: Iterable[tuple[Always | Eventually | Respond, ...]],
    frame_s: float,
) -> Cells:
    ends, cuts = [mission.duration_s], [mission.duration_s]
    for formula in itertools.chain.from_iterable(formulas):
        for start, end in formula.window.intervals:
            cuts += [start, end]
            ends.append(end)
            if isinstance(formula, Respond):
                ends.append(end + formula.within_s)
    return Cells(max(ends), cuts, frame_s)


def _vehicles(part: Part) -> tuple[str, ...]:
    if isinstance(part, RespondPart):
        return part.trigger.vehicles + part.response.vehicles
    assert isinstance(part, AlwaysPart | EventuallyPart)
    return part.track.vehicles


def _settled(part: Part, j: int, closed: int) -> int | None:
    """Verdict about cell ``j`` of the window, None while time is left."""
    match part:
        case AlwaysPart():
            return part.now(j)
        case EventuallyPart():
            if part.verdict or closed <= part.window[-1]:
                return part.verdict or None
            return part.track.verdicts[j] or UNKNOWN
        case RespondPart():
            if j in part.answers:
                return part.answers[j]
            deadline = part.cells.edges[j + 1] + part.within_s
            return None if deadline > part.cells.edges[closed] else UNKNOWN
        case _:
            raise TypeError(type(part).__name__)
