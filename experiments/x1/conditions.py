"""Conditions under which the records of X1 are judged (ADR 0012).

Every flight is judged under each condition of the plan: losses, outages
of one group at a time, a clock error, a real receiver and limits that are
too low on purpose. Nothing is flown again. A condition changes the
messages (link and errors) or what the twin was told (declared limits).
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from random import Random
from typing import Any

from mission_dt.link import LinkConfig, parse_link_config
from mission_dt.mission.spec import Limits, MissionSpec, Vehicle
from mission_dt.monitor.methods import METHODS, TWIN, with_limits
from mission_dt.monitor.sets import Report

from .draw import derive
from .plan import RANDOM
from .report import type_of
from .scenario import GROUPS, KINDS

BOAT_ALTITUDE_M = 0.5
BOAT_ALTITUDE_MPS = 0.5
"""Limits of the altitude of the boats, which the mission file leaves out
(decision D188)."""

PRECISE_M = 0.5
"""Position and altitude error of the second precision (decision D187)."""

CLOCK_ERROR_S = 0.1
RECEIVER_CEP_M = 2.5
RECEIVER_LIMIT_M = 8.0
RECEIVER_MEMORY_S = 60.0
FAST_MEMORY_S = 15.0
SLOW_MEMORY_S = 1259.0
"""The error of a receiver changes slowly: its correlation falls to 1/e in
this time. Published times go from seconds to minutes, so the condition is
judged again with a short and with a long one (decision D193)."""

EARLIEST_S = 5.0
"""An outage starts after some messages arrived."""


@dataclass(frozen=True)
class Condition:
    """One way to judge a flight.

    ``outage_s`` is the length of the outage of each group. ``rate`` makes
    the declared speeds this share of the largest ones seen in the
    calibration flights, so that the assumptions fail. ``receiver_s`` is
    the time in which the error of a receiver loses its memory, and
    ``extra`` marks a condition that repeats another one with other values:
    it is reported, but it is not part of the tests of the plan.
    """

    name: str
    loss: float = 0.0
    outage_s: float = 0.0
    precise: bool = False
    clock_error: bool = False
    receiver_s: float | None = None
    extra: bool = False
    rate: float | None = None
    methods: tuple[str, ...] = METHODS

    @property
    def assumptions_hold(self) -> bool:
        """Tell whether theorem T1 promises that no verdict is wrong."""
        return self.rate is None and self.receiver_s is None


_LINKS = (
    ("loss-0", 0.0, 0.0),
    ("loss-10", 0.1, 0.0),
    ("loss-30", 0.3, 0.0),
    ("loss-50", 0.5, 0.0),
    ("loss-70", 0.7, 0.0),
    ("outage-1", 0.1, 1.0),
    ("outage-5", 0.1, 5.0),
    ("outage-15", 0.1, 15.0),
    ("worst", 0.3, 15.0),
)
MAIN = "outage-5"

CONDITIONS = (
    *(Condition(name, loss, outage) for name, loss, outage in _LINKS),
    Condition("clock-error", 0.1, 5.0, clock_error=True, methods=(TWIN,)),
    Condition("receiver", 0.1, 5.0, receiver_s=RECEIVER_MEMORY_S),
    Condition("rates-75", 0.1, 5.0, rate=0.75, methods=(TWIN,)),
    Condition("rates-50", 0.1, 5.0, rate=0.50, methods=(TWIN,)),
    *(
        Condition(
            f"{name}-precise", loss, outage, precise=True, methods=(TWIN,)
        )
        for name, loss, outage in _LINKS
    ),
    Condition("receiver-fast", 0.1, 5.0, receiver_s=FAST_MEMORY_S, extra=True),
    Condition("receiver-slow", 0.1, 5.0, receiver_s=SLOW_MEMORY_S, extra=True),
)
"""The 13 conditions of the plan. The others were added after the plan was
frozen and before any result was seen: the nine of the links again with the
second precision (D187), and the receiver with two other times (D193)."""

Content = Mapping[str, Any]


def outages(content: Content, length_s: float) -> dict[str, float]:
    """Start of the outage of each group of a flight.

    In the planned block, two violations in three start during the outage
    of their group, after the share of it that the plan has drawn. The
    outages of the random block never look at the violations.
    """
    flight, starts = content["flight"], {}
    duration = float(content["result"]["duration_s"])
    for i, group in enumerate(GROUPS):
        plan = content["groups"][group]["outage"]
        start = float(plan["start_s"])
        kind = flight["kinds"][i] if flight["kinds"] else None
        if flight["block"] != RANDOM and plan["during_violation"] and kind:
            violation = _violation(content, group, KINDS[kind])
            if violation is not None:
                start = violation - float(plan["share"]) * length_s
        latest = min(duration, 300.0) - length_s
        starts[group] = min(max(start, EARLIEST_S), latest)
    return starts


def _violation(content: Content, group: str, kind: str) -> float | None:
    """When the planned violation of a group really started."""
    starts = [
        float(when["start_s"])
        for name, verdict in content["result"]["verdicts"].items()
        if type_of(name) == kind
        for when in verdict["when"]
        if when["vehicles"][0].partition("-")[0] == group
    ]
    return min(starts, default=None)


def link_of(condition: Condition, content: Content) -> LinkConfig:
    """Losses and outages of a condition, for the vehicles of a flight."""
    vehicles = list(content["result"]["vehicles"])
    up: dict[str, Any] = {}
    if condition.loss:
        up = {"loss": "bernoulli", "p": condition.loss}
    windows = []
    if condition.outage_s:
        for group, start in outages(content, condition.outage_s).items():
            windows.append(
                {
                    "vehicles": [
                        i
                        for i, name in enumerate(vehicles)
                        if name.partition("-")[0] == group
                    ],
                    "start_s": start,
                    "end_s": start + condition.outage_s,
                }
            )
    return parse_link_config({"link": {"up": up, "partitions": windows}})


def mission_for(
    condition: Condition,
    mission: MissionSpec,
    largest: Mapping[str, Mapping[str, float]] | None = None,
) -> MissionSpec:
    """Limits that the twin is told in a condition.

    ``largest`` has the largest speeds of the calibration flights, by
    class of vehicle, and is needed only for limits that are too low.
    """

    def change(vehicle: Vehicle) -> Limits:
        limits, vehicle_class = vehicle.limits, vehicle.vehicle_class
        if vehicle_class == "boat":
            limits = replace(
                limits,
                altitude_error_m=BOAT_ALTITUDE_M,
                vertical_rate_mps=BOAT_ALTITUDE_MPS,
            )
        if condition.precise:
            limits = replace(
                limits, position_error_m=PRECISE_M, altitude_error_m=PRECISE_M
            )
        if condition.clock_error:
            limits = replace(limits, clock_error_s=CLOCK_ERROR_S)
        if condition.receiver_s is not None:
            limits = replace(limits, position_error_m=RECEIVER_LIMIT_M)
        if condition.rate is not None:
            if largest is None:
                raise ValueError(f"{condition.name} needs the largest speeds")
            seen = largest[vehicle_class]
            limits = replace(
                limits,
                speed_mps=condition.rate * seen["level_rate_mps"],
                drift_mps=0.0,
                vertical_rate_mps=max(
                    condition.rate * seen["vertical_rate_mps"],
                    BOAT_ALTITUDE_MPS if vehicle_class == "boat" else 0.0,
                ),
                # The velocity set would hide the fault of the rates.
                velocity_error_mps=None,
                acceleration_mps2=None,
            )
        return limits

    return with_limits(mission, change)


def errors_of(
    condition: Condition, flight_seed: int
) -> Callable[[str, Report], Report] | None:
    """Errors that a condition adds to the reports, or None.

    They depend on the seed of the flight and on the vehicle only, so
    every method receives the same ones.
    """
    if condition.clock_error:
        shifts: dict[str, float] = {}

        def shift(vehicle: str, report: Report) -> Report:
            if vehicle not in shifts:
                draw = Random(derive(f"{flight_seed:x}", f"clock/{vehicle}"))
                shifts[vehicle] = (2 * draw.random() - 1) * CLOCK_ERROR_S
            return replace(report, tau=report.tau + shifts[vehicle])

        return shift
    if condition.receiver_s is not None:
        memory_s = condition.receiver_s
        receivers: dict[str, _Receiver] = {}

        def misplace(vehicle: str, report: Report) -> Report:
            if vehicle not in receivers:
                receivers[vehicle] = _Receiver(
                    derive(f"{flight_seed:x}", f"receiver/{vehicle}"),
                    memory_s,
                )
            east, north = receivers[vehicle].error(report.tau)
            return replace(
                report, east=report.east + east, north=report.north + north
            )

        return misplace
    return None


class _Receiver:
    """Horizontal error of a satellite receiver, once a second.

    Each axis is a first-order Gauss-Markov process. Between two seconds
    the error goes in a straight line, so it does not depend on which
    messages arrived.
    """

    def __init__(self, seed: int, memory_s: float) -> None:
        self._draw = Random(seed).random
        # Half of the readings of two equal normal axes fall in the CEP.
        self._sigma = RECEIVER_CEP_M / math.sqrt(2 * math.log(2))
        self._keep = math.exp(-1 / memory_s)
        self._first = -60
        self._errors = [(self._new(), self._new())]

    def _new(self) -> float:
        # Box and Muller: only random() keeps its sequence in every version.
        size = math.sqrt(-2 * math.log(1 - self._draw()))
        return self._sigma * size * math.cos(2 * math.pi * self._draw())

    def error(self, tau: float) -> tuple[float, float]:
        """Error to the east and to the north at an instant."""
        at = max(0.0, tau - self._first)
        i = int(at)
        fresh = math.sqrt(1 - self._keep**2)
        while len(self._errors) < i + 2:
            east, north = self._errors[-1]
            self._errors.append(
                (
                    self._keep * east + fresh * self._new(),
                    self._keep * north + fresh * self._new(),
                )
            )
        (a, b), (c, d) = self._errors[i], self._errors[i + 1]
        u = at - i
        return a + u * (c - a), b + u * (d - b)
