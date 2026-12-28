"""Confidence of the twin in X1: what it learns and how good it is.

The calibration flights teach the confidence (ADR 0013) and are never used
to evaluate it. Five ways to give a number are compared, always on the same
unknown verdicts:

- ``measured``: the deviations measured in the calibration flights;
- ``corrected``: the same number after the correction, which is the one
  that the twin gives;
- ``announced``: like ``corrected``, for a twin that also knows the move
  that the vehicle had started before its last message (decision D196);
- ``uniform``: the vehicle is anywhere in its set, with the same chance;
- ``constant``: always the share of met cases of that type of objective.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from random import Random
from typing import Any

from mission_dt.mission.motion import Track
from mission_dt.mission.spec import MissionSpec
from mission_dt.monitor import FAILS, UNKNOWN, Monitor, Report
from mission_dt.monitor.calibration import (
    Logistic,
    Reading,
    deviations_from,
    fit,
    from_content,
    joined,
    share_met,
    to_content,
)
from mission_dt.monitor.confidence import (
    MAX_AGE_S,
    Confidence,
    Course,
    Deviations,
    Measured,
    Model,
    Position,
    Subject,
    Uniform,
)
from mission_dt.monitor.replay import PartTruth, report_of
from mission_dt.record.reader import MissionRecord

from .conditions import CONDITIONS, Condition, errors_of
from .report import type_of
from .scenario import scenario

MEASURED, CORRECTED, ANNOUNCED = "measured", "corrected", "announced"
UNIFORM, CONSTANT = "uniform", "constant"
WAYS = (CORRECTED, MEASURED, UNIFORM, CONSTANT, ANNOUNCED)

NOW, SO_FAR = "now", "so_far"
READINGS = (NOW, SO_FAR)

EXACT, RECEIVER = "exact", "receiver"
"""Kinds of position error, each with deviations of its own."""

LOOK_EVERY = 8
"""Cells between two readings: one reading a second."""
BINS = 10
ROWS_PER_GROUP = 1

Content = Mapping[str, Any]


def sensor_of(condition: Condition) -> str | None:
    """Kind of calibration of a condition, None when it gets no number.

    The conditions added for the second precision and for the other
    receivers, and those with limits that are too low, are about the
    definite verdicts only.
    """
    if condition.extra or condition.rate is not None:
        return None
    if condition.name.endswith("-precise"):
        return None
    return EXACT if condition.receiver_s is None else RECEIVER


MAIN = tuple(c for c in CONDITIONS if sensor_of(c) is not None)


# --------------------------------------------------- the announced move
def announced_course(content: Content) -> Course:
    """Course of a vehicle that finishes the move that it had started."""
    flight = content["flight"]
    paths = scenario(int(flight["seed"]), flight["kinds"]).paths
    known: dict[tuple[str, float], Any] = {}

    def course(vehicle: str, report: Report, t: float) -> Position:
        key = (vehicle, report.tau)
        if key not in known:
            known[key] = paths[vehicle].announced(report.tau)
        path = known[key]
        a, b = path.place(max(0.0, report.tau)), path.place(max(0.0, t))
        return (
            report.east + b[0] - a[0],
            report.north + b[1] - a[1],
            report.altitude + b[2] - a[2],
        )

    return course


# ------------------------------------------------------------- learning
def measure(
    content: Content, record: MissionRecord, mission: MissionSpec
) -> dict[str, Deviations]:
    """Deviations of one calibration flight, by way and position error."""
    flight = content["flight"]
    seed, name = int(flight["seed"]), str(flight["id"])
    tracks = {
        v: Track.of(v, record.truth[v], mission.frame, record.t0)
        for v in mission.vehicles
    }
    reports = {
        v: [report_of(b, mission.frame, record.t0) for b in bodies]
        for v, bodies in record.telemetry.items()
    }
    draw = Random(f"deviations/{seed:x}")
    last = mission.duration_s - MAX_AGE_S - 1.0
    count = ROWS_PER_GROUP * max(1, len(mission.groups))
    instants = [draw.uniform(1.0, last) for _ in range(count)]
    receiver = next(c for c in MAIN if c.receiver_s is not None)
    change = errors_of(receiver, seed)
    assert change is not None
    noisy = {v: [change(v, r) for r in rs] for v, rs in reports.items()}
    course = announced_course(content)
    common = (mission, tracks)
    return {
        EXACT: deviations_from(*common, reports, instants, name),
        ANNOUNCED: deviations_from(*common, reports, instants, name, course),
        RECEIVER: deviations_from(*common, noisy, instants, name),
    }


@dataclass
class Learned:
    """Everything that the calibration flights taught.

    ``corrections`` and ``constants`` are kept by position error, by
    reading and by type of objective.
    """

    deviations: Mapping[str, Deviations]
    corrections: Mapping[str, Mapping[str, Mapping[str, Logistic]]] = field(
        default_factory=dict
    )
    constants: Mapping[str, Mapping[str, Mapping[str, float]]] = field(
        default_factory=dict
    )

    def without(self, flight: str) -> Learned:
        """Return what the other flights taught, to judge this one."""
        return Learned(
            {k: d.without(flight) for k, d in self.deviations.items()}
        )

    def to_content(self) -> dict[str, Any]:
        """Return the content of a JSON file."""
        return {
            "deviations": {
                k: to_content(d) for k, d in self.deviations.items()
            },
            "corrections": {
                sensor: {
                    reading: {
                        kind: [c.slope, c.offset] for kind, c in found.items()
                    }
                    for reading, found in readings.items()
                }
                for sensor, readings in self.corrections.items()
            },
            "constants": self.constants,
        }

    @staticmethod
    def of(content: Content) -> Learned:
        """Read what :meth:`to_content` wrote."""
        return Learned(
            {k: from_content(d) for k, d in content["deviations"].items()},
            {
                sensor: {
                    reading: {kind: Logistic(*c) for kind, c in found.items()}
                    for reading, found in readings.items()
                }
                for sensor, readings in content["corrections"].items()
            },
            content["constants"],
        )


# ------------------------------------------------------------- watching
@dataclass(frozen=True, slots=True)
class Case:
    """One unknown verdict, with the raw number of each sampler."""

    reading: str
    kind: str
    said: Mapping[str, float | None]
    met: bool


class Watch:
    """Reads the confidence of every unknown verdict once a second.

    A case is one vehicle, or one pair, of one objective: only there is
    the confidence a number and not a range.
    """

    def __init__(
        self,
        monitor: Monitor,
        models: Mapping[str, Model],
        truth: Mapping[str, tuple[PartTruth, ...]],
    ) -> None:
        self.monitor, self.truth = monitor, truth
        self.samplers = {
            name: Confidence(monitor, model) for name, model in models.items()
        }
        self.cases: list[Case] = []
        self._parts: dict[str, dict[Subject, list[int]]] = {}
        for name, parts in monitor.parts.items():
            found = self._parts.setdefault(name, {})
            for i, part in enumerate(parts):
                subject = tuple(sorted(set(part.vehicles)))
                found.setdefault(subject, []).append(i)

    def __call__(self, monitor: Monitor, j: int) -> None:
        """Read the present verdicts when cell ``j`` has ended."""
        if (j + 1) % LOOK_EVERY:  # the first messages come before it
            return
        start, end = monitor.cells.bounds(j)
        for name, subjects in self._parts.items():
            if monitor.now(name) != UNKNOWN:
                continue
            said = {
                key: sampler.subjects_now(name)
                for key, sampler in self.samplers.items()
            }
            for subject, numbers in subjects.items():
                values = {i: monitor.parts[name][i].now(j) for i in numbers}
                if UNKNOWN not in values.values():
                    continue
                met = not any(
                    s < end and e > start
                    for i, value in values.items()
                    if value == UNKNOWN
                    for s, e in self.truth[name][i].broken
                )
                self._add(NOW, name, subject, said, met)

    def finish(self) -> None:
        """Read the verdicts about the whole mission, at its end."""
        for name, subjects in self._parts.items():
            if self.monitor.verdict(name) != UNKNOWN:
                continue
            said = {
                key: sampler.subjects_so_far(name)
                for key, sampler in self.samplers.items()
            }
            for subject, numbers in subjects.items():
                parts = self.monitor.parts[name]
                values = {i: parts[i].verdict for i in numbers}
                if UNKNOWN not in values.values() or FAILS in values.values():
                    continue
                truths = [
                    self.truth[name][i].met
                    for i, value in values.items()
                    if value == UNKNOWN
                ]
                if None not in truths:
                    self._add(SO_FAR, name, subject, said, all(truths))

    def _add(
        self,
        reading: str,
        name: str,
        subject: Subject,
        said: Mapping[str, Mapping[Subject, float | None]],
        met: bool,
    ) -> None:
        self.cases.append(
            Case(
                reading,
                type_of(name),
                {key: found.get(subject) for key, found in said.items()},
                met,
            )
        )


def models_of(
    condition: Condition,
    mission: MissionSpec,
    learned: Learned,
    content: Content,
) -> dict[str, Model]:
    """Samplers of a condition; the receiver has no announced move."""
    sensor = sensor_of(condition)
    if sensor is None:
        return {}
    models: dict[str, Model] = {
        MEASURED: Measured(mission, learned.deviations[sensor]),
        UNIFORM: Uniform(mission),
    }
    if sensor == EXACT:
        models[ANNOUNCED] = Measured(
            mission, learned.deviations[ANNOUNCED], announced_course(content)
        )
    return models


# ---------------------------------------------------- learning, part two
def counts_of(cases: Iterable[Case]) -> dict[str, Any]:
    """Count equal readings, by sampler, reading and type.

    The numbers of a sampler are shares of a few hundred samples, so few
    of them are different.
    """
    found: dict[str, Any] = {}
    for case in cases:
        for sampler, said in case.said.items():
            if said is None:
                continue
            by_kind = found.setdefault(sampler, {}).setdefault(
                case.reading, {}
            )
            seen = by_kind.setdefault(case.kind, {})
            key = f"{said:.6f}"
            total, met = seen.get(key, (0, 0))
            seen[key] = (total + 1, met + case.met)
    return found


def _readings(
    counts: Mapping[str, Content], sampler: str, reading: str, kind: str
) -> list[Reading]:
    found = []
    for flight, by_sampler in counts.items():
        seen = by_sampler.get(sampler, {}).get(reading, {}).get(kind, {})
        for said, (total, met) in seen.items():
            if met:
                found.append(Reading(flight, float(said), True, met))
            if total > met:
                found.append(Reading(flight, float(said), False, total - met))
    return found


def learn(
    deviations: Mapping[str, Deviations],
    counts: Mapping[str, Mapping[str, Content]],
) -> Learned:
    """Learn the corrections and the constants.

    ``counts`` has what :func:`counts_of` gave, by position error and by
    calibration flight.
    """
    corrections: dict[str, dict[str, dict[str, Logistic]]] = {}
    constants: dict[str, dict[str, dict[str, float]]] = {}
    samplers = {
        EXACT: (EXACT, MEASURED),
        RECEIVER: (RECEIVER, MEASURED),
        ANNOUNCED: (EXACT, ANNOUNCED),
    }
    for name, (sensor, sampler) in samplers.items():
        for reading in READINGS:
            kinds = sorted(
                {
                    kind
                    for by_sampler in counts.get(sensor, {}).values()
                    for kind in by_sampler.get(sampler, {}).get(reading, {})
                }
            )
            for kind in kinds:
                seen = _readings(counts[sensor], sampler, reading, kind)
                corrections.setdefault(name, {}).setdefault(reading, {})[
                    kind
                ] = fit(seen)
                if name != ANNOUNCED:
                    constants.setdefault(name, {}).setdefault(reading, {})[
                        kind
                    ] = share_met(seen)
    return Learned(deviations, corrections, constants)


def join_deviations(
    parts: Sequence[Mapping[str, Deviations]],
) -> dict[str, Deviations]:
    """Join the deviations of the calibration flights."""
    return {key: joined(p[key] for p in parts) for key in parts[0]}


# -------------------------------------------------------------- scoring
def numbers_of(
    case: Case, learned: Learned, sensor: str
) -> dict[str, float | None]:
    """Give the number of each way for one case.

    A type of objective that no calibration flight left unknown has no
    correction and no constant: the number is not changed, and the
    constant is one half.
    """

    def corrected(name: str, said: float | None) -> float | None:
        if said is None:
            return None
        found = learned.corrections.get(name, {}).get(case.reading, {})
        return found.get(case.kind, Logistic())(said)

    raw = case.said.get(MEASURED)
    constants = learned.constants.get(sensor, {}).get(case.reading, {})
    numbers = {
        CORRECTED: corrected(sensor, raw),
        MEASURED: raw,
        UNIFORM: case.said.get(UNIFORM),
        CONSTANT: constants.get(case.kind, 0.5),
    }
    if ANNOUNCED in case.said:
        numbers[ANNOUNCED] = corrected(ANNOUNCED, case.said[ANNOUNCED])
    return numbers


def score_cases(
    cases: Iterable[Case], learned: Learned, sensor: str
) -> dict[str, Any]:
    """Add up the errors, by reading, type of objective and way.

    ``error`` is the sum of the squared errors (Brier). ``paired`` has the
    cases in which the corrected number exists too, with the error of this
    way and of the corrected one, so that a way which is silent in some
    cases is still compared fairly. ``bins`` has, for each tenth, the
    cases, the sum of the numbers and the cases that were met.
    """
    found: dict[str, Any] = {}
    for case in cases:
        numbers = numbers_of(case, learned, sensor)
        twin = numbers[CORRECTED]
        ways = found.setdefault(case.reading, {}).setdefault(case.kind, {})
        for way, said in numbers.items():
            total = ways.setdefault(
                way,
                {
                    **{"cases": 0, "silent": 0, "met": 0},
                    **{"error": 0.0, "paired": [0, 0.0, 0.0]},
                    "bins": [[0, 0.0, 0] for _ in range(BINS)],
                },
            )
            if said is None:
                total["silent"] += 1
                continue
            total["cases"] += 1
            total["met"] += case.met
            error = (said - case.met) ** 2
            total["error"] += error
            if twin is not None:
                total["paired"][0] += 1
                total["paired"][1] += error
                total["paired"][2] += (twin - case.met) ** 2
            place = total["bins"][min(BINS - 1, math.floor(said * BINS))]
            place[0] += 1
            place[1] += said
            place[2] += case.met
    return found
