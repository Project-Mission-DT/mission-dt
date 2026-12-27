"""The twin and the methods it is compared with in X1 (ADR 0012).

Every method judges the same objectives from the same messages. They
differ only in what a report says about the time after it:

- ``twin``: the places that the declared limits allow, with verdicts
  that are guaranteed;
- ``last_report``: the vehicle stays where its last report put it;
- ``dead_reckoning``: it goes on from there with its last velocity;
- ``complete_data``: its last report, and unknown while a message is
  missing. This is the rule of an event monitor, which knows that a
  message is missing but not how far the vehicle can have gone.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import replace

from ..mission.spec import Limits, MissionSpec, SignalLimits, Vehicle
from .engine import Monitor
from .sets import Known, Report


def exact(limits: Limits) -> Limits:
    """Limits of a method that takes every report as exact and lasting."""
    return Limits(
        *(0.0, 0.0, 0.0),
        signals={name: SignalLimits(0.0, 0.0) for name in limits.signals},
    )


def _point(report: Report, limits: Limits, east: float, north: float) -> Known:
    return Known(((0.0, east, north),), (report,), (0.0,), exact(limits))


def _last(reports: tuple[Report, ...], end: float) -> Report | None:
    """Last report before the end, if any."""
    return reports[0] if reports[0].tau <= end else None


def last_report(
    reports: tuple[Report, ...], limits: Limits, start: float, end: float
) -> Known | None:
    """Keep the vehicle at its last report."""
    report = _last(reports, end)
    if report is None:
        return None
    return _point(report, limits, report.east, report.north)


def dead_reckoning(
    reports: tuple[Report, ...], limits: Limits, start: float, end: float
) -> Known | None:
    """Move the vehicle on from its last report with its last velocity."""
    report = _last(reports, end)
    if report is None:
        return None
    east, north = report.velocity or (0.0, 0.0)
    ahead = (start + end) / 2 - report.tau
    return _point(
        report,
        limits,
        report.east + east * ahead,
        report.north + north * ahead,
    )


def complete_data(
    period_s: float,
) -> Callable[[tuple[Report, ...], Limits, float, float], Known | None]:
    """Last report, but nothing while a message is missing.

    After the last report received, a message counts as missing when two
    periods went by without it, which leaves one period for its delay.
    """

    def build(
        reports: tuple[Report, ...], limits: Limits, start: float, end: float
    ) -> Known | None:
        report = _last(reports, end)
        if report is None:
            return None
        if len(reports) == 2:
            missing = reports[1].seq != report.seq + 1
        else:
            missing = report.tau < start and end - report.tau > 2 * period_s
        if missing:
            return None
        return _point(report, limits, report.east, report.north)

    return build


TWIN = "twin"
LAST_REPORT = "last_report"
DEAD_RECKONING = "dead_reckoning"
COMPLETE_DATA = "complete_data"
METHODS = (TWIN, LAST_REPORT, DEAD_RECKONING, COMPLETE_DATA)


def monitor_of(method: str, mission: MissionSpec) -> Monitor:
    """Monitor of a mission by one of the methods."""
    if method == TWIN:
        return Monitor(mission)
    # The envelope alarm belongs to the twin: without limits of motion
    # there is nothing to compare the reports with.
    if method == LAST_REPORT:
        return Monitor(
            _without_alarm(mission),
            build=last_report,
            simple=True,
            judge_again=False,
        )
    if method == DEAD_RECKONING:
        return Monitor(
            _without_alarm(mission),
            build=dead_reckoning,
            simple=True,
            judge_again=False,
        )
    if method == COMPLETE_DATA:
        return Monitor(
            _without_alarm(mission),
            build=complete_data(mission.telemetry_period_s),
            simple=True,
        )
    raise ValueError(f"unknown method: {method}")


def _without_alarm(mission: MissionSpec) -> MissionSpec:
    def open_limits(vehicle: Vehicle) -> Limits:
        signals = vehicle.limits.signals
        return Limits(
            *(math.inf, 0.0, 0.0),
            altitude_error_m=math.inf,
            signals={n: SignalLimits(math.inf, 0.0) for n in signals},
        )

    return with_limits(mission, open_limits)


def with_limits(
    mission: MissionSpec, change: Callable[[Vehicle], Limits]
) -> MissionSpec:
    """Copy of the mission with other limits for every vehicle."""
    return replace(
        mission,
        vehicles={
            name: replace(vehicle, limits=change(vehicle))
            for name, vehicle in mission.vehicles.items()
        },
    )
