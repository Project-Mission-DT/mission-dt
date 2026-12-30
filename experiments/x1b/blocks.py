"""Writes the flight of each block of X1b, from its line in the plan."""

from __future__ import annotations

import functools
import math
import tomllib
from collections import Counter
from collections.abc import Sequence
from dataclasses import asdict, replace

from experiments.x1.draw import Draw, derive
from experiments.x1.scenario import scenario as x1_scenario
from mission_dt.mission import MissionSpec, parse_mission
from mission_dt.mission.reach import FEASIBLE, INFEASIBLE, worst
from mission_dt.sitl.environment import LAND, WATER, Environment

from .mission import X1
from .plan import BRIDGE, LIMIT, FlightPlan
from .scenario import (
    BEHIND,
    CAPABILITY_MPS,
    LEAN_DEG,
    WINDY,
    Planned,
    environment_of,
    fixed_parameters,
    pair,
    route_check,
)
from .shape import FORMS
from .weather import weather

LOADS = {
    "feasible": (0.88, 0.97),
    "depends": (0.75, 0.90),
    "infeasible as planned": (1.06, 1.35),
}
"""Share of the speed of a quadcopter that the mean wind leaves needed, in
the block near the limit."""

GUST_LOAD = (1.08, 1.25)
"""The same with the gusts, when the answer wanted is *depends*."""


@functools.lru_cache(maxsize=16)
def _pair(
    seed: int, period: str, kinds: tuple[str | None, ...] | None, zones: int
) -> dict[str, Planned]:
    """Both flights of a pair: they are flown one after the other."""
    return pair(seed, period, kinds, zones, FORMS)


def write(plan: FlightPlan) -> Planned:
    """Write one flight of the plan."""
    if plan.block == BRIDGE:
        return bridge(plan.seed, plan.period, plan.kinds)
    made = _pair(plan.seed, plan.period, plan.kinds, plan.zones)[plan.form]
    if plan.block == LIMIT:
        assert plan.target is not None
        return near_limit(made, plan.seed, plan.target)
    return made


@functools.cache
def _x1() -> tuple[str, MissionSpec]:
    text = X1.read_text(encoding="utf-8")
    return text, parse_mission(tomllib.loads(text))


def bridge(
    seed: int, period: str, kinds: Sequence[str | None] | None
) -> Planned:
    """Fly the mission of X1 with the vehicles and the wind of X1b.

    The weather is drawn again while the route check refuses it.
    """
    text, mission = _x1()
    tracks = x1_scenario(seed, kinds)
    refused: Counter[str] = Counter()
    for sky in range(10_000):
        w, windy = weather(period, Draw(derive(str(seed), f"weather/{sky}")))
        refused[WINDY] += windy
        environment = environment_of(None, w)
        checked = route_check(mission, tracks.rows, environment)
        if worst(checked) != INFEASIBLE:
            break
        refused[BEHIND] += 1
    else:
        raise RuntimeError(f"no weather for the bridge flight {seed}")
    about = {
        "place": {"form": "x1"},
        "forbidden_areas": [],
        "weather": asdict(w),
        "check": {
            "answer": worst(checked),
            "vehicles": {n: asdict(r) for n, r in checked.items()},
        },
        "groups": tracks.groups,
        "profile": {
            "quadcopter_lean_deg": LEAN_DEG,
            "capability_mps": CAPABILITY_MPS,
        },
        "refused_before": {k: v for k, v in refused.items() if v},
    }
    flown = replace(tracks, conditions=fixed_parameters(environment))
    return Planned(flown, text, environment, about)


def _with_wind(
    e: Environment, over_land: float, peak: float | None
) -> Environment:
    factor = e.mean_mps[WATER] / e.mean_mps[LAND] if e.mean_mps[LAND] else 1.0
    water = over_land * factor
    gusts = (
        tuple(replace(g, peak_mps=round(peak, 2)) for g in e.gusts)
        if peak is not None
        else ()
    )
    means = {LAND: round(over_land, 3), WATER: round(water, 3)}
    return replace(e, mean_mps=means, gusts=gusts, turbulence=0.0)


def near_limit(made: Planned, seed: int, target: str) -> Planned:
    """Change the wind of a flight until its plan is near the limit.

    These flights test the route check, not the twin: the wind may be
    stronger than any that would be accepted for a mission.
    """
    mission = parse_mission(tomllib.loads(made.mission))
    rows = made.tracks.rows
    quads = {n: r for n, r in rows.items() if "quad" in n}
    draw = Draw(derive(str(seed), "limit"))

    def load(wind: float, peak: float | None, gusts: bool) -> float:
        checked = route_check(
            mission, quads, _with_wind(made.environment, wind, peak)
        )
        return max(
            r.gust_load if gusts else r.mean_load for r in checked.values()
        )

    def find(wanted: float, fixed: float | None) -> float:
        low, high = fixed or 0.0, 25.0
        for _ in range(12):
            middle = (low + high) / 2
            value = (
                load(middle, None, False)
                if fixed is None
                else load(fixed, middle, True)
            )
            low, high = (middle, high) if value < wanted else (low, middle)
        return low

    wind = find(draw.between(*LOADS[target]), None)
    peak = None
    if target not in (FEASIBLE, INFEASIBLE):
        peak = find(draw.between(*GUST_LOAD), wind)
    environment = _with_wind(made.environment, wind, peak)
    checked = route_check(mission, rows, environment)
    about = {
        **made.about,
        "check": {
            "answer": worst(checked),
            "wanted": target,
            "vehicles": {n: asdict(r) for n, r in checked.items()},
        },
        "wind_changed_to": {
            "mean_mps": dict(environment.mean_mps),
            "gust_mps": peak,
        },
    }
    if math.isclose(wind, 25.0, abs_tol=0.01):
        raise RuntimeError(f"no wind near the limit for flight {seed}")
    flown = replace(made.tracks, conditions=fixed_parameters(environment))
    return Planned(flown, made.mission, environment, about)
