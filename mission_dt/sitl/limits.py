"""Whether a simulated flight respected the limits that its mission declares.

The verdicts of the twin are guaranteed only while every vehicle respects
its declared limits (ADR 0008), so each flight is compared with them. The
true state gives the motion, and the difference between the telemetry and
the true state gives the errors.

The true state is dated by its arrival, a few milliseconds late at times.
The acceleration is therefore the change of the true velocity over about
half a second, not between two samples. A report that falls between two
true states that are far apart is not compared, because the second state
arrived late and its date is wrong.
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from ..mission.geometry import LocalFrame
from ..mission.spec import Limits, MissionSpec
from ..record.format import TrueState
from ..record.reader import MissionRecord

SPAN_S = 0.5
"""Time over which a change of velocity is measured."""

ON_TIME_S = 0.04
"""Longest time between two true states used to check a report."""

Vector = tuple[float, float, float]


@dataclass(frozen=True)
class Observed:
    """Largest values seen in one flight, for one vehicle."""

    level_rate_mps: float
    vertical_rate_mps: float
    acceleration_mps2: float
    position_error_m: float
    altitude_error_m: float
    velocity_error_mps: float

    def over(self, limits: Limits, surface: bool) -> tuple[str, ...]:
        """Names of the declared limits that the vehicle went past.

        A surface vehicle is taken to stay at altitude 0, so only its
        horizontal motion is compared.
        """
        declared = {
            "level_rate_mps": limits.horizontal_rate_mps,
            "position_error_m": limits.position_error_m,
            "velocity_error_mps": limits.velocity_error_mps,
            "acceleration_mps2": limits.acceleration_mps2,
        }
        if not surface:
            declared["vertical_rate_mps"] = limits.vertical_rate_mps
            declared["altitude_error_m"] = limits.altitude_error_m
        return tuple(
            name
            for name, limit in declared.items()
            if limit is not None and getattr(self, name) > limit
        )


def observe_all(
    record: MissionRecord, mission: MissionSpec
) -> dict[str, Observed]:
    """Observe every vehicle of a record while its mission lasted."""
    start, end = record.t0, record.t0 + mission.duration_s
    result = {}
    for name in mission.vehicles:
        states = [s for s in record.truth[name] if start <= s.t <= end]
        reports = [
            m for m in record.telemetry[name] if start < m["t_meas"] < end
        ]
        result[name] = observe(states, reports, mission.frame)
    return result


def observe(
    states: Sequence[TrueState],
    reports: Sequence[Mapping[str, Any]],
    frame: LocalFrame,
) -> Observed:
    """Observe one vehicle from its true states and its telemetry."""
    if len(states) < 2:
        raise ValueError("too few true states")
    errors = list(_errors(states, reports, frame))
    return Observed(
        level_rate_mps=max(math.hypot(s.v_east, s.v_north) for s in states),
        vertical_rate_mps=max(abs(s.v_up) for s in states),
        acceleration_mps2=_acceleration(states),
        position_error_m=max((e[0] for e in errors), default=0.0),
        altitude_error_m=max((e[1] for e in errors), default=0.0),
        velocity_error_mps=max((e[2] for e in errors), default=0.0),
    )


def _acceleration(states: Sequence[TrueState]) -> float:
    largest = 0.0
    first = 0
    for state in states:
        while state.t - states[first + 1].t >= SPAN_S:
            first += 1
        before = states[first]
        span = state.t - before.t
        if span >= SPAN_S:
            change = math.hypot(
                state.v_east - before.v_east, state.v_north - before.v_north
            )
            largest = max(largest, change / span)
    return largest


def _between(states: Sequence[TrueState], t: float) -> TrueState | None:
    """Find the true state at time ``t``, on the line between two samples."""
    i = bisect.bisect_right(states, t, key=lambda s: s.t)
    if i == 0 or i == len(states):
        return None
    a, b = states[i - 1], states[i]
    if b.t - a.t > ON_TIME_S:
        return None
    u = (t - a.t) / (b.t - a.t)

    def mix(x: float, y: float) -> float:
        return x + u * (y - x)

    return TrueState(
        t=t,
        lat=mix(a.lat, b.lat),
        lon=mix(a.lon, b.lon),
        alt=mix(a.alt, b.alt),
        yaw=a.yaw,
        v_east=mix(a.v_east, b.v_east),
        v_north=mix(a.v_north, b.v_north),
        v_up=mix(a.v_up, b.v_up),
    )


def _errors(
    states: Sequence[TrueState],
    reports: Sequence[Mapping[str, Any]],
    frame: LocalFrame,
) -> Iterator[Vector]:
    """Yield the errors of position, altitude and velocity of each report."""
    for report in reports:
        true = _between(states, report["t_meas"])
        if true is None:
            continue
        lat, lon, altitude = report["gps"]
        x, y = frame.to_local(lat, lon)
        x0, y0 = frame.to_local(true.lat, true.lon)
        yaw = report["att"][2]
        ahead, right = report["vel"][:2]
        north = ahead * math.cos(yaw) - right * math.sin(yaw)
        east = ahead * math.sin(yaw) + right * math.cos(yaw)
        yield (
            math.hypot(x - x0, y - y0),
            abs(altitude - true.alt),
            math.hypot(east - true.v_east, north - true.v_north),
        )
