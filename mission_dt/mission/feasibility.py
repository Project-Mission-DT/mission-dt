"""Check, before the mission, which objectives can be confirmed (ADR 0008).

The twin confirms an objective only when every position that a vehicle
may have satisfies it. An objective with little room may then be met by
the vehicles and still never be confirmed. The check compares the room
that the objective leaves with what the declared limits need:

- **contradiction**: no position satisfies the objective;
- **never sure**: even a report taken in the middle of the frame, the
  best case, leaves an uncertainty as large as the room, so one report
  of each vehicle cannot confirm it;
- **not guaranteed**: with normal telemetry, a sure verdict is not
  guaranteed even at the best place. The test is the one of the formal
  model, which uses the last position and the largest rates only, so the
  twin may still do better when vehicles report their velocity.

A polygon is judged by its widest point and, for an objective that must
hold all the time, by the share of its area that leaves enough room: a
narrow strip with one wide corner is reported. A corridor has the same
room along its whole path.

It looks at the conditions of one vehicle or one pair at a time, and
joins the distance limits that several objectives put on the same pair.
It does not look for conflicts between regions and distances, nor for a
short narrow passage in a wide region.
"""

from __future__ import annotations

import functools
import math
from collections.abc import Iterator
from dataclasses import dataclass

from ..model import Params
from .geometry import Region
from .objectives import (
    ALTITUDE,
    AllOf,
    Always,
    And,
    Apart,
    AtLeast,
    AtMost,
    Atom,
    Condition,
    Inside,
    Near,
    Not,
    Timed,
    TimeWindow,
    atoms,
)
from .spec import Limits, MissionSpec

CONTRADICTION = "contradiction"
NEVER_SURE = "never sure"
NOT_GUARANTEED = "not guaranteed"
SEVERITIES = (CONTRADICTION, NEVER_SURE, NOT_GUARANTEED)

FRAME_S = Params().T_f
ENOUGH_SHARE = 0.5
"""Share of a polygon below which too little of it leaves enough room."""


@dataclass(frozen=True)
class Finding:
    """One problem of one objective, with the numbers behind it.

    ``share`` is the part of the region that leaves enough room, when the
    region has enough of it only in some places.
    """

    severity: str
    objective: str
    about: str
    room: float
    needed: float
    unit: str = "m"
    share: float | None = None


def distance_slack(
    a: Limits, b: Limits, age_s: float, apart_s: float
) -> float:
    """Room over a distance limit that guarantees a sure verdict.

    ``age_s`` is the largest distance in time between an instant of the
    frame and the report used, and ``apart_s`` the one between the two
    reports. Altitude counts: errors and rates of the horizontal position
    and of the altitude are joined as the sides of a right triangle.
    """
    error = math.hypot(a.position_error_m, a.altitude_error_m) + math.hypot(
        b.position_error_m, b.altitude_error_m
    )
    rate_a = math.hypot(a.horizontal_rate_mps, a.vertical_rate_mps)
    rate_b = math.hypot(b.horizontal_rate_mps, b.vertical_rate_mps)
    return (
        2 * error
        + rate_a * (a.clock_error_s + age_s)
        + rate_b * (b.clock_error_s + age_s)
        + min(rate_a, rate_b) * apart_s
    )


def check_mission(mission: MissionSpec) -> tuple[Finding, ...]:
    """List the objectives that leave too little room, worst first."""
    every = (f for o in mission.objectives for f in _objective(mission, o))
    found = list(dict.fromkeys(every))
    found.sort(key=lambda f: SEVERITIES.index(f.severity))
    return tuple(found)


def _parts(formula: Timed) -> Iterator[tuple[TimeWindow, Timed]]:
    if isinstance(formula, AllOf):
        for part in formula.parts:
            yield from _parts(part)
    else:
        yield formula.window, formula


def _objective(mission: MissionSpec, name: str) -> Iterator[Finding]:
    formula = mission.objectives[name].formula
    seen: set[tuple[str, str]] = set()
    for window, part in _parts(formula):
        # A condition that must hold once needs one sure frame; one that
        # must always hold needs a sure verdict in every frame.
        lasting = isinstance(part, Always)
        # To stay out of a region leaves all the room outside it.
        outside = (
            set(_kept_out(part.condition))
            if isinstance(part, Always)
            else set()
        )
        for atom in atoms(part):
            if atom in outside:
                continue
            match atom:
                case Inside(vehicle, region):
                    key = (vehicle, region.name)
                    if key not in seen:
                        seen.add(key)
                        yield from _inside(
                            mission, name, vehicle, atom, lasting
                        )
                case Near():
                    yield from _near(mission, name, atom, window, part)
                case AtLeast() | AtMost() if lasting:
                    key = (atom.vehicle, atom.quantity)
                    if key not in seen:
                        seen.add(key)
                        yield from _band(mission, name, key, part)


def _kept_out(condition: Condition) -> Iterator[Atom]:
    """Yield the regions that vehicles must not be in."""
    match condition:
        case Not(Inside() as atom):
            yield atom
        case And(parts):
            for part in parts:
                yield from _kept_out(part)


def _judge(
    objective: str,
    about: str,
    room: float,
    best: float,
    sure: float | None,
    unit: str = "m",
) -> Iterator[Finding]:
    if room <= 0:
        yield Finding(CONTRADICTION, objective, about, room, 0.0, unit)
    elif room <= best:
        yield Finding(NEVER_SURE, objective, about, room, best, unit)
    elif sure is not None and room <= sure:
        yield Finding(NOT_GUARANTEED, objective, about, room, sure, unit)


def _normal_age(mission: MissionSpec) -> float:
    """Oldest report of a frame while no message is lost."""
    return mission.telemetry_period_s + FRAME_S


def _inside(
    mission: MissionSpec,
    name: str,
    vehicle: str,
    atom: Inside,
    lasting: bool,
) -> Iterator[Finding]:
    limits = mission.vehicles[vehicle].limits
    age = _normal_age(mission) + limits.clock_error_s
    sure = 2 * limits.position_error_m + limits.horizontal_rate_mps * age
    about = f"{vehicle} in {atom.region.name}"
    room = atom.region.widest_point[1]
    best = limits.horizontal_radius(FRAME_S / 2)
    yield from _judge(name, about, room, best, sure if lasting else None)
    if lasting and room > sure and isinstance(atom.region, Region):
        share = _share(atom.region, sure)
        if share < ENOUGH_SHARE:
            yield Finding(NOT_GUARANTEED, name, about, room, sure, share=share)


@functools.lru_cache(maxsize=256)
def _share(region: Region, distance_m: float) -> float:
    return region.share_beyond(distance_m)


def _near(
    mission: MissionSpec,
    name: str,
    atom: Near,
    window: TimeWindow,
    own: Timed,
) -> Iterator[Finding]:
    a = mission.vehicles[atom.first].limits
    b = mission.vehicles[atom.second].limits
    pair = {atom.first, atom.second}
    nearest = max(
        (
            other.distance_m
            for objective in mission.objectives.values()
            for when, part in _parts(objective.formula)
            if part is own
            or (isinstance(part, Always) and when.overlaps(window))
            for other in atoms(part)
            if isinstance(other, Apart) and {other.first, other.second} == pair
        ),
        default=None,
    )
    about = f"{atom.first} and {atom.second} at most {atom.distance_m:g} m"
    room = atom.distance_m
    if nearest is not None:
        about += f", at least {nearest:g} m"
        room = (atom.distance_m - nearest) / 2
    best = a.cylinder_radius(FRAME_S / 2) + b.cylinder_radius(FRAME_S / 2)
    period = mission.telemetry_period_s
    sure = distance_slack(a, b, _normal_age(mission), period)
    lasting = isinstance(own, Always)
    yield from _judge(name, about, room, best, sure if lasting else None)


def _band(
    mission: MissionSpec, name: str, key: tuple[str, str], part: Timed
) -> Iterator[Finding]:
    vehicle, quantity = key
    low, high = -math.inf, math.inf
    for atom in atoms(part):
        if not isinstance(atom, AtLeast | AtMost):
            continue
        if (atom.vehicle, atom.quantity) != key:
            continue
        if isinstance(atom, AtLeast):
            low = max(low, atom.bound)
        else:
            high = min(high, atom.bound)
    if math.isinf(low) or math.isinf(high):
        return
    limits = mission.vehicles[vehicle].limits
    if quantity == ALTITUDE:
        error, rate = limits.altitude_error_m, limits.vertical_rate_mps
    else:
        signal = limits.signals[quantity]
        error, rate = signal.error, signal.rate_per_s
    age = _normal_age(mission) + limits.clock_error_s
    yield from _judge(
        name,
        f"{quantity} of {vehicle} from {low:g} to {high:g}",
        (high - low) / 2,
        limits.radius(quantity, FRAME_S / 2),
        2 * error + rate * age,
        "m" if quantity == ALTITUDE else "",
    )
