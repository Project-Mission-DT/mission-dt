"""How likely an objective is met when its verdict is unknown (ADR 0013).

A definite verdict is proved and needs no number. For an unknown one, the
vehicle is placed where many calibration flights would have put it: each
sample is one deviation from the course that was measured in one of those
flights. The confidence is the share of the samples in which the objective
is met. Samples outside the sets of the monitor are left out, so the
number never contradicts what is already known.

The samples are kept side by side: bit ``i`` of an integer says whether
something is true in sample ``i``. "And", "or" and "not" are then the
operations of the language on integers.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from random import Random
from typing import Protocol

from ..mission.geometry import Place
from ..mission.objectives import (
    ALTITUDE,
    And,
    Apart,
    AtLeast,
    AtMost,
    Condition,
    CountAtLeast,
    Inside,
    Near,
    Not,
    Or,
    ReachedBefore,
    vehicles_of,
)
from ..mission.spec import MissionSpec
from .engine import Monitor, settled
from .parts import AlwaysPart, EventuallyPart, Part, RespondPart
from .sets import Known, Report
from .state import FAILS, HOLDS, UNKNOWN
from .tracks import Track

STEP_S = 0.25
"""Time between two ages of a measured deviation."""

MAX_AGE_S = 16.0
"""Longest silence for which there is a number.

It covers an outage of 15 s, the longest of the calibration, and the few
messages that may be lost right before and after it.
"""

AGES = round(MAX_AGE_S / STEP_S) + 1
LOOK_EVERY = 2
"""Cells between two instants at which a past stretch is looked at."""

SLOW_MPS = 0.3
EDGE = 1e-6

Position = tuple[float, float, float]
Course = Callable[[str, Report, float], Position]
"""Where a vehicle should be at a time, seen from its last report."""

Deviation = tuple[float, ...]
"""Metres ahead, to the right and up, then the signals by name."""

Row = Mapping[str, Sequence[Sequence[Deviation]]]
"""Deviations of the vehicles of one group from one instant on.

For each class, one path for each vehicle; for each path, one deviation
for each age. The vehicles of a row felt the same wind.
"""


def straight_on(vehicle: str, report: Report, t: float) -> Position:
    """Go on from the report with its velocity and altitude."""
    ahead = t - report.tau
    east, north = report.velocity or (0.0, 0.0)
    return (
        report.east + east * ahead,
        report.north + north * ahead,
        report.altitude,
    )


def heading_of(report: Report) -> tuple[float, float]:
    """Direction of travel; north for a vehicle that hardly moves."""
    east, north = report.velocity or (0.0, 0.0)
    speed = math.hypot(east, north)
    return (east / speed, north / speed) if speed > SLOW_MPS else (0.0, 1.0)


@dataclass(frozen=True)
class Deviations:
    """Deviations measured in calibration flights.

    ``signals`` names the signals of each class, in the order in which the
    deviations have them, and ``flights`` the flight of each row.
    """

    signals: Mapping[str, tuple[str, ...]]
    rows: tuple[Row, ...]
    flights: tuple[str, ...]

    def without(self, flight: str) -> Deviations:
        """Leave out the rows of a flight, to judge that flight."""
        kept = [i for i, name in enumerate(self.flights) if name != flight]
        return Deviations(
            self.signals,
            tuple(self.rows[i] for i in kept),
            tuple(self.flights[i] for i in kept),
        )


@dataclass(slots=True)
class Cloud:
    """Sampled states of one vehicle at one instant.

    ``allowed`` has the samples that are inside the sets of the monitor.
    """

    east: Sequence[float]
    north: Sequence[float]
    others: Mapping[str, Sequence[float]]
    allowed: int


class Model(Protocol):
    """Places the samples of a vehicle at an instant."""

    size: int

    def cloud(
        self, vehicle: str, reports: tuple[Report, ...], found: Known, t: float
    ) -> Cloud | None:
        """Return the samples at ``t``, None when the model has none."""


def mask_of(values: Sequence[bool]) -> int:
    """Integer whose bit ``i`` is ``values[i]``."""
    if not values:
        return 0
    return int("".join("1" if v else "0" for v in reversed(values)), 2)


def _allowed(
    east: Sequence[float],
    north: Sequence[float],
    others: Mapping[str, Sequence[float]],
    found: Known,
) -> int:
    allowed = (1 << len(east)) - 1
    for radius, x, y in found.discs:
        limit = (radius + EDGE) ** 2
        allowed &= mask_of(
            [
                (a - x) ** 2 + (b - y) ** 2 <= limit
                for a, b in zip(east, north, strict=True)
            ]
        )
    for name, values in others.items():
        low, high = found.interval(name)
        allowed &= mask_of([low - EDGE <= v <= high + EDGE for v in values])
    return allowed


class Measured:
    """Places a vehicle on its course plus the deviations measured.

    Two vehicles of a group take their deviations from the same row, so a
    pair is judged with what was measured on pairs. Between groups nothing
    ties the rows. When a later report exists, each sample is bent so that
    it ends there.
    """

    def __init__(
        self,
        mission: MissionSpec,
        deviations: Deviations,
        course: Course = straight_on,
    ) -> None:
        self.mission, self.deviations = mission, deviations
        self.course = course
        self.size = len(deviations.rows)
        self._seats = _seats(mission)
        self._columns: dict[
            tuple[str, int], tuple[tuple[float, ...], ...]
        ] = {}

    def cloud(
        self, vehicle: str, reports: tuple[Report, ...], found: Known, t: float
    ) -> Cloud | None:
        """Return the samples at ``t``, None outside the calibration."""
        first = reports[0]
        last = reports[1] if len(reports) > 1 else None
        if not self.size or first.tau > t + EDGE:
            return None
        if (last.tau if last else t) - first.tau > MAX_AGE_S + EDGE:
            return None
        east, north, others = self._sample(vehicle, first, t)
        if last is not None:
            share = (t - first.tau) / (last.tau - first.tau)
            x, y, z = self._sample(vehicle, first, last.tau)
            east = _bend(east, x, last.east, share)
            north = _bend(north, y, last.north, share)
            others = {
                name: _bend(values, z[name], value, share)
                for name, values in others.items()
                if (value := last.quantity(name)) is not None
            }
        return Cloud(east, north, others, _allowed(east, north, others, found))

    def _sample(
        self, vehicle: str, report: Report, t: float
    ) -> tuple[list[float], list[float], dict[str, list[float]]]:
        age = min(max(0.0, t - report.tau) / STEP_S, AGES - 1.0)
        i = min(int(age), AGES - 2)
        u = age - i
        a, b = self._column(vehicle, i), self._column(vehicle, i + 1)
        ahead, right, up, *signals = (
            [p + u * (q - p) for p, q in zip(x, y, strict=True)]
            for x, y in zip(a, b, strict=True)
        )
        east, north, altitude = self.course(vehicle, report, t)
        e, n = heading_of(report)
        others = {ALTITUDE: [altitude + d for d in up]}
        name_of = self.deviations.signals.get(self._class(vehicle), ())
        for name, values in zip(name_of, signals, strict=True):
            level = report.quantity(name)
            if level is not None:
                others[name] = [level + d for d in values]
        return (
            [east + p * e + q * n for p, q in zip(ahead, right, strict=True)],
            [north + p * n - q * e for p, q in zip(ahead, right, strict=True)],
            others,
        )

    def _class(self, vehicle: str) -> str:
        return self.mission.vehicles[vehicle].vehicle_class

    def _column(self, vehicle: str, age: int) -> tuple[tuple[float, ...], ...]:
        """Deviations of every sample at one age, one tuple for each axis."""
        key = (vehicle, age)
        if key not in self._columns:
            rows, name = self.deviations.rows, self._class(vehicle)
            shift, seat = self._seats[vehicle]
            shift = round(shift * len(rows))
            chosen = []
            for i in range(len(rows)):
                paths = rows[(i + shift) % len(rows)][name]
                # Every vehicle of a class takes its turn in every path,
                # and two of the same group never share one.
                chosen.append(paths[(seat + i) % len(paths)][age])
            self._columns[key] = tuple(zip(*chosen, strict=True))
        return self._columns[key]


def _bend(
    values: Sequence[float], ends: Sequence[float], goal: float, share: float
) -> list[float]:
    return [
        v + share * (goal - end) for v, end in zip(values, ends, strict=True)
    ]


def _seats(mission: MissionSpec) -> dict[str, tuple[float, int]]:
    """Give each vehicle the shift of its group and its place in it."""
    groups = [group.vehicles for group in mission.groups.values()]
    alone = set(mission.vehicles).difference(*groups)
    groups += [(name,) for name in mission.vehicles if name in alone]
    seats = {}
    for i, group in enumerate(groups):
        count: dict[str, int] = {}
        for name in group:
            kind = mission.vehicles[name].vehicle_class
            seats[name] = (i / len(groups), count.get(kind, 0))
            count[kind] = count.get(kind, 0) + 1
    return seats


class Uniform:
    """Places a vehicle anywhere in its set, with the same chance.

    Each sample keeps its relative place in the disc while the disc grows,
    so that a stretch of time is judged on a path and not on jumps. It is
    the simple method that the measured deviations are compared with.
    """

    def __init__(
        self, mission: MissionSpec, size: int = 300, seed: int = 1
    ) -> None:
        self.size = size
        draw = Random(seed)
        self._spots = {}
        for name in mission.vehicles:
            spots = []
            for _ in range(size):
                r = math.sqrt(draw.random())
                angle = 2 * math.pi * draw.random()
                spots.append(
                    (r * math.cos(angle), r * math.sin(angle), draw.random())
                )
            self._spots[name] = spots

    def cloud(
        self, vehicle: str, reports: tuple[Report, ...], found: Known, t: float
    ) -> Cloud | None:
        """Return the samples at ``t``."""
        radius, x, y = found.discs[0]
        spots = self._spots[vehicle]
        others = {}
        for name in (ALTITUDE, *found.limits.signals):
            low, high = found.interval(name)
            if math.isfinite(high - low):
                others[name] = [low + s * (high - low) for _, _, s in spots]
        east = [x + radius * e for e, _, _ in spots]
        north = [y + radius * n for _, n, _ in spots]
        return Cloud(east, north, others, _allowed(east, north, others, found))


@dataclass(frozen=True)
class Chance:
    """Confidence that an objective is met: a number, or a range.

    The range is for objectives of several vehicles. What ties their
    errors is not known, so only the limits that always hold are given
    (decision D86).
    """

    low: float
    high: float


class NoNumberError(LookupError):
    """The calibration does not cover this case."""


Correction = Callable[[float], float]
Subject = tuple[str, ...]


class Confidence:
    """Confidence of the unknown verdicts of a monitor.

    ``corrections`` has one correction for each kind of objective, learned
    from the calibration flights (``calibration.py``). ``kind_of`` gives
    the kind of an objective, the declared one if it is not given.
    """

    def __init__(
        self,
        monitor: Monitor,
        model: Model,
        corrections: Mapping[str, Correction] | None = None,
        kind_of: Callable[[str], str] | None = None,
    ) -> None:
        self.monitor, self.model = monitor, model
        self.corrections = corrections or {}
        objectives = monitor.mission.objectives
        self.kind_of = kind_of or (lambda name: objectives[name].kind)
        self.everything = (1 << model.size) - 1
        self._subjects = {
            name: _by_subject(parts) for name, parts in monitor.parts.items()
        }
        self._frame = -1
        self._clouds: dict[tuple[str, int], Cloud | None] = {}
        self._answers: dict[tuple[Condition, int], tuple[int, int]] = {}
        self._reached: dict[ReachedBefore, list[tuple[int, int, int]]] = {}

    # -------------------------------------------------------- readings
    def now(self, name: str) -> Chance | None:
        """Confidence of the present verdict, None without a number."""
        return self._join(name, self.subjects_now(name), self._asked_now(name))

    def so_far(self, name: str) -> Chance | None:
        """Confidence that the objective was met until now."""
        return self._join(
            name, self.subjects_so_far(name), len(self._subjects[name])
        )

    def subjects_now(self, name: str) -> dict[Subject, float | None]:
        """Share of the samples, by the vehicles of each unknown part."""
        j = self.monitor.closed - 1
        if j < 0:
            return {}
        return self._shares(
            name,
            lambda part: part.now(j) == UNKNOWN,
            lambda part: self._now(part, j),
        )

    def subjects_so_far(self, name: str) -> dict[Subject, float | None]:
        """Like :meth:`subjects_now`, from the start until now."""
        closed = self.monitor.closed

        def unknown(part: Part) -> bool:
            return part.verdict != FAILS and any(
                settled(part, j, closed) == UNKNOWN
                for j in part.window
                if j < closed
            )

        return self._shares(name, unknown, self._until_now)

    # --------------------------------------------------------- numbers
    def _asked_now(self, name: str) -> int:
        j = self.monitor.closed - 1
        return sum(
            any(part.now(j) is not None for part in parts)
            for parts in self._subjects[name].values()
        )

    def _join(
        self, name: str, shares: Mapping[Subject, float | None], asked: int
    ) -> Chance | None:
        """Join the vehicles; the ones that are not unknown count as met."""
        if not shares or None in shares.values():
            return None
        correct = self.corrections.get(self.kind_of(name), float)
        chances = [correct(share) for share in shares.values() if share]
        if asked == 1:
            return Chance(chances[0], chances[0])
        lost = math.fsum(1 - c for c in chances)
        return Chance(max(0.0, 1 - lost), min(chances))

    def _shares(
        self,
        name: str,
        unknown: Callable[[Part], bool],
        answer: Callable[[Part], tuple[int, int]],
    ) -> dict[Subject, float | None]:
        self._new_frame()
        found: dict[Subject, float | None] = {}
        for subject, parts in self._subjects[name].items():
            open_parts = [part for part in parts if unknown(part)]
            if not open_parts:
                continue
            found[subject] = None
            if not self.monitor.alarmed.isdisjoint(subject):
                continue
            met = allowed = self.everything
            try:
                for part in open_parts:
                    holds, kept = answer(part)
                    met, allowed = met & holds, allowed & kept
            except NoNumberError:
                continue
            total = allowed.bit_count()
            if total:
                # Never 0 or 1: the verdict is unknown, after all.
                share = ((met & allowed).bit_count() + 0.5) / (total + 1)
                found[subject] = share
        return found

    def _new_frame(self) -> None:
        if self._frame != self.monitor.frames:
            self._frame = self.monitor.frames
            self._clouds.clear()
            self._answers.clear()
            self._reached.clear()

    # ----------------------------------------------- samples of a part
    def _now(self, part: Part, j: int) -> tuple[int, int]:
        match part:
            case AlwaysPart():
                return self._holds(part.track.condition, j)
            case EventuallyPart():
                return self._somewhere(part.track.condition, part.window)
            case RespondPart():
                return self._answered(part, part.due(j), j)
            case _:
                raise TypeError(type(part).__name__)

    def _until_now(self, part: Part) -> tuple[int, int]:
        closed = self.monitor.closed
        if isinstance(part, EventuallyPart):
            return self._somewhere(part.track.condition, part.window)
        met = allowed = self.everything
        for j in _looked_at(
            [
                j
                for j in part.window
                if j < closed and settled(part, j, closed) == UNKNOWN
            ]
        ):
            if isinstance(part, RespondPart):
                holds, kept = self._answered(part, j, part.deadline(j))
            else:
                assert isinstance(part, AlwaysPart)
                holds, kept = self._holds(part.track.condition, j)
            met, allowed = met & holds, allowed & kept
        return met, allowed

    def _somewhere(
        self, condition: Condition, window: Sequence[int]
    ) -> tuple[int, int]:
        """Find the samples in which it holds in some of the cells."""
        verdicts = self._track(condition).verdicts
        met, allowed = 0, self.everything
        for i in _looked_at([i for i in window if verdicts[i] != FAILS]):
            holds, kept = self._holds(condition, i)
            met, allowed = met | holds, allowed & kept
        return met, allowed

    def _answered(
        self, part: RespondPart, k: int, last: int
    ) -> tuple[int, int]:
        """Find the samples that ask nothing in cell ``k``, or answer."""
        asked, kept = self._holds(part.trigger.condition, k)
        met, allowed = self._somewhere(
            part.response.condition, range(k, last + 1)
        )
        return self.everything & ~asked | met, allowed & kept

    # ------------------------------------------ samples of a condition
    def _track(self, condition: Condition) -> Track:
        monitor = self.monitor
        for tracks in (monitor.atoms, monitor.befores, monitor.combined):
            if condition in tracks:
                return tracks[condition]
        raise KeyError(condition)

    def _holds(self, condition: Condition, j: int) -> tuple[int, int]:
        """Find where it holds as a cell ends, and what is allowed."""
        verdict = self._track(condition).verdicts[j]
        if verdict == HOLDS:
            return self.everything, self.everything
        if verdict == FAILS:
            return 0, self.everything
        key = (condition, j)
        if key not in self._answers:
            self._answers[key] = self._look(condition, j)
        return self._answers[key]

    def _look(self, condition: Condition, j: int) -> tuple[int, int]:
        match condition:
            case Not(part):
                holds, allowed = self._part(part, j)
                return self.everything & ~holds, allowed
            case And(parts) | Or(parts) | CountAtLeast(_, parts):
                found = [self._part(part, j) for part in parts]
                allowed = self.everything
                for _, kept in found:
                    allowed &= kept
                masks = [holds for holds, _ in found]
                match condition:
                    case And():
                        return _at_least(len(masks), masks), allowed
                    case Or():
                        return _at_least(1, masks), allowed
                    case CountAtLeast(count, _):
                        return _at_least(count, masks), allowed
            case ReachedBefore():
                return self._look_back(condition, j)
        return self._atom(condition, j)

    def _part(self, condition: Condition, j: int) -> tuple[int, int]:
        """Like :meth:`_holds`, for a part that may have no track."""
        try:
            return self._holds(condition, j)
        except KeyError:
            return self._look(condition, j)

    def _look_back(self, condition: ReachedBefore, j: int) -> tuple[int, int]:
        """Follow each sample from the start: the place, then the event."""
        place = Inside(condition.vehicle, condition.region)
        places = self._track(place).verdicts
        events = self._track(condition.event).verdicts
        done = self._reached.setdefault(condition, [])
        reached, happened, allowed = (
            done[-1] if done else (0, 0, self.everything)
        )
        for i in range(len(done), j + 1):
            if places[i] != FAILS or events[i] != FAILS:
                there, kept = self._holds(place, i)
                event, also = self._holds(condition.event, i)
                reached |= there & ~happened
                happened |= event
                allowed &= kept & also
            done.append((reached, happened, allowed))
        reached, _, allowed = done[j]
        return reached, allowed

    def _atom(self, atom: Condition, j: int) -> tuple[int, int]:
        clouds = [self._cloud(vehicle, j) for vehicle in vehicles_of(atom)]
        allowed = self.everything
        for cloud in clouds:
            allowed &= cloud.allowed
        match atom:
            case Inside(_, region):
                return _inside(region, clouds[0]), allowed
            case AtLeast(_, name, bound):
                values = _values(clouds[0], name)
                return mask_of([v >= bound for v in values]), allowed
            case AtMost(_, name, bound):
                values = _values(clouds[0], name)
                return mask_of([v <= bound for v in values]), allowed
            case Apart(_, _, distance):
                squares = _squares(*clouds)
                return mask_of([d >= distance**2 for d in squares]), allowed
            case Near(_, _, distance):
                squares = _squares(*clouds)
                return mask_of([d <= distance**2 for d in squares]), allowed
            case _:
                raise TypeError(type(atom).__name__)

    def _cloud(self, vehicle: str, j: int) -> Cloud:
        key = (vehicle, j)
        if key not in self._clouds:
            t = self.monitor.cells.edges[j + 1]
            fleet = self.monitor.fleet
            reports = fleet.histories[vehicle].select(t, t)
            found = fleet.over(vehicle, t, t) if reports else None
            self._clouds[key] = (
                self.model.cloud(vehicle, reports, found, t) if found else None
            )
        cloud = self._clouds[key]
        if cloud is None:
            raise NoNumberError(vehicle)
        return cloud


def _by_subject(parts: Sequence[Part]) -> dict[Subject, tuple[Part, ...]]:
    """Put together the parts about the same vehicles.

    They are judged on the same samples, so what ties them is kept.
    """
    found: dict[Subject, tuple[Part, ...]] = {}
    for part in parts:
        subject = tuple(sorted(set(part.vehicles)))
        found[subject] = (*found.get(subject, ()), part)
    return found


def _looked_at(cells: Sequence[int]) -> list[int]:
    """Choose one cell in every few, and the last one."""
    chosen = list(cells[::LOOK_EVERY])
    if cells and chosen[-1] != cells[-1]:
        chosen.append(cells[-1])
    return chosen


def _at_least(count: int, masks: Sequence[int]) -> int:
    """Find the samples that are in ``count`` masks or more."""
    levels = [0] * count
    for mask in masks:
        for i in range(count - 1, 0, -1):
            levels[i] |= levels[i - 1] & mask
        levels[0] |= mask
    return levels[-1]


def _inside(region: Place, cloud: Cloud) -> int:
    return mask_of(
        [
            region.margin(place) >= 0
            for place in zip(cloud.east, cloud.north, strict=True)
        ]
    )


def _values(cloud: Cloud, name: str) -> Sequence[float]:
    if name not in cloud.others:
        raise NoNumberError(name)
    return cloud.others[name]


def _squares(a: Cloud, b: Cloud) -> list[float]:
    """Squared distance of two vehicles in each sample."""
    return [
        (x - u) ** 2 + (y - v) ** 2 + (z - w) ** 2
        for x, y, z, u, v, w in zip(
            *(a.east, a.north, _values(a, ALTITUDE)),
            *(b.east, b.north, _values(b, ALTITUDE)),
            strict=True,
        )
    ]
