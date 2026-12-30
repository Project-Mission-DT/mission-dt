"""The 700 flights of X1b: blocks, types of flight and sessions.

The main block crosses four characteristics: form of the place, time of
the day, forbidden areas or none, and planned or random behaviour. Its 24
combinations have 20 flights each. Flights come in pairs that differ only
in the form (decisions D205 and D206).
"""

from __future__ import annotations

import itertools
from collections.abc import Sequence
from dataclasses import dataclass

from experiments.x1.draw import Draw, derive
from experiments.x1.scenario import KINDS as X1_KINDS

from .scenario import GROUPS, KINDS, ZONE_KINDS
from .shape import CIRCULAR, FORMS, IRREGULAR
from .weather import AFTERNOON, MORNING, NIGHT, PERIODS

CALIBRATION = "calibration"
PLANNED = "planned"
RANDOM = "random"
BRIDGE = "bridge"
LIMIT = "limit"
BLOCKS = (CALIBRATION, PLANNED, RANDOM, BRIDGE, LIMIT)
X1_FORM = "x1"
"""Place of the bridge flights: the mission of X1, unchanged."""

TARGETS = ("feasible", "depends", "infeasible as planned")
"""Answers wanted from the route check in the block near the limit."""

Kinds = tuple[str | None, ...]


@dataclass(frozen=True)
class Size:
    """How many flights a campaign has, and how they are flown.

    ``each`` is the number of pairs in each of the twelve combinations of
    the main block; ``calibration`` and ``limit`` count pairs too, and
    ``bridge`` counts flights.
    """

    calibration: int = 50
    each: int = 20
    bridge: int = 80
    limit: int = 20
    calm_share: float = 0.2
    session: int = 50
    together: int = 5
    together_slow: int = 4


FULL = Size()
REHEARSAL = Size(calibration=1, each=0, bridge=1, limit=1, session=5)
"""Size of the campaign written by :func:`rehearsal_of`."""


@dataclass(frozen=True)
class FlightPlan:
    """One flight. ``pair`` names the draw that it shares with its twin."""

    id: str
    session: int
    block: str
    form: str
    period: str
    zones: int
    kinds: Kinds | None
    pair: str
    seed: int
    target: str | None = None


def _deal(names: Sequence[str], slots: int, draw: Draw) -> list[str]:
    """Return every name the same number of times, give or take one."""
    whole, rest = divmod(slots, len(names))
    extra = draw.shuffled(list(names))[:rest]
    return draw.shuffled([*list(names) * whole, *extra])


def deal_kinds(
    zones: Sequence[int], calm_share: float, draw: Draw
) -> list[Kinds]:
    """Share the 20 kinds out among planned pairs.

    ``zones`` holds the number of forbidden areas of each pair. A pair has
    at most one violation of a forbidden area, and only if it has one.
    """
    calm = set()
    for has_zone in (False, True):
        here = [i for i, z in enumerate(zones) if bool(z) == has_zone]
        calm |= set(draw.shuffled(here)[: round(len(here) * calm_share)])
    busy = [i for i in range(len(zones)) if i not in calm]
    slots = len(busy) * len(GROUPS)
    pool = _deal(list(KINDS), slots, draw)
    of_zones = [k for k in pool if k in ZONE_KINDS]
    others = [k for k in pool if k not in ZONE_KINDS]
    hosts = draw.shuffled([i for i in busy if zones[i]])[: len(of_zones)]
    spare = len(of_zones) - len(hosts)
    if spare > 0:  # a small campaign may have too few forbidden areas
        others += draw.shuffled(list(X1_KINDS))[:spare]
        of_zones = of_zones[: len(hosts)]
    result: list[Kinds] = [(None,) * len(GROUPS)] * len(zones)
    given = dict(zip(hosts, of_zones, strict=True))
    for i in busy:
        kinds = [given[i]] if i in given else []
        while len(kinds) < len(GROUPS):
            kinds.append(others.pop())
        result[i] = tuple(draw.shuffled(kinds))
    return result


@dataclass(frozen=True)
class _Pair:
    block: str
    period: str
    zones: int
    planned: bool
    target: str | None = None


def _some_zones(draw: Draw) -> int:
    return draw.one_of((1, 2, 3))


def _mixed(pairs: int, block: str, draw: Draw) -> list[_Pair]:
    """Pairs that go through the twelve combinations in turn."""
    cells = itertools.cycle(itertools.product((True, False), (0, 1), PERIODS))
    return [
        _Pair(block, period, _some_zones(draw) if zone else 0, planned)
        for (planned, zone, period), _ in zip(
            cells, range(pairs), strict=False
        )
    ]


def _name(block: str, number: int, form: str) -> str:
    suffix = {CIRCULAR: "c", IRREGULAR: "i"}.get(form, "")
    return f"{block[0]}-{number:03d}{suffix}"


def flights_of(master: str, size: Size = FULL) -> tuple[FlightPlan, ...]:
    """Every flight of a campaign, in the order of the sessions."""
    draw = Draw(derive(master, "x1b/plan"))
    first = _mixed(size.calibration, CALIBRATION, draw)
    main = [
        _Pair(
            PLANNED if planned else RANDOM,
            *(period, _some_zones(draw) if zone else 0, planned),
        )
        for planned, zone, period in itertools.product(
            (True, False), (0, 1), PERIODS
        )
        for _ in range(size.each)
    ]
    limit = [
        _Pair(LIMIT, PERIODS[i % 3], 0, True, TARGETS[i % 3])
        for i in range(size.limit)
    ]
    flights: list[FlightPlan] = []
    _add(flights, first, size, master, 1)
    bridge = _bridge(size, master, draw)
    rest = draw.shuffled([*main, *limit, *bridge])
    sessions = -(-len(flights) // size.session)
    _add(flights, rest, size, master, 1 + sessions)
    return tuple(flights)


Item = _Pair | tuple[str, Kinds | None]


def _bridge(size: Size, master: str, draw: Draw) -> list[Item]:
    """Flights with the mission of X1: half planned and half random."""
    planned = size.bridge - size.bridge // 2
    calm = round(planned * size.calm_share)
    share = Draw(derive(master, "x1b/kinds/bridge"))
    pool = _deal(list(X1_KINDS), (planned - calm) * len(GROUPS), share)
    kinds: list[Kinds | None] = [
        tuple(pool[i : i + 3]) for i in range(0, len(pool), 3)
    ]
    kinds += [(None,) * 3] * calm + [None] * (size.bridge - planned)
    periods = _deal(list(PERIODS), size.bridge, share)
    return list(zip(periods, draw.shuffled(kinds), strict=True))


def _add(
    flights: list[FlightPlan],
    items: Sequence[Item],
    size: Size,
    master: str,
    session: int,
) -> None:
    """Give names, kinds, seeds and sessions to pairs and bridge flights."""
    blocks = {i.block for i in items if isinstance(i, _Pair)}
    kinds: dict[int, Kinds] = {}
    for block in (CALIBRATION, PLANNED):
        if block in blocks:
            here = [
                n
                for n, i in enumerate(items)
                if isinstance(i, _Pair) and i.block == block and i.planned
            ]
            zones = [items[n].zones for n in here]  # type: ignore[union-attr]
            share = Draw(derive(master, f"x1b/kinds/{block}"))
            dealt = deal_kinds(zones, size.calm_share, share)
            kinds.update(zip(here, dealt, strict=True))
    numbers: dict[str, int] = {}
    done = 0
    for n, item in enumerate(items):
        block = item.block if isinstance(item, _Pair) else BRIDGE
        numbers[block] = number = numbers.get(block, 0) + 1
        name = _name(block, number, "")
        seed = derive(master, f"x1b/flight/{name}")
        for form in FORMS if isinstance(item, _Pair) else (X1_FORM,):
            if isinstance(item, _Pair):
                calm: Kinds = (None,) * len(GROUPS)
                own = kinds.get(n, calm) if item.planned else None
                about = (item.period, item.zones, own)
                target = item.target
            else:
                about, target = (item[0], 0, item[1]), None
            flights.append(
                FlightPlan(
                    *(_name(block, number, form), session, block, form),
                    *(*about, name, seed, target),
                )
            )
            done += 1
        if done >= size.session:
            session, done = session + 1, 0


def rehearsal_of(master: str) -> tuple[FlightPlan, ...]:
    """Ten flights that show every block, in two sessions of five."""
    zones_broken = ("zone-flight", None, "zone-navigation")
    others = ("path-wrong-way", "area-returns", None)
    of_x1 = ("visit-late", None, "altitude-low")
    calm = (None,) * len(GROUPS)
    rows: list[tuple[str, str, str, int, Kinds | None]] = [
        *((CALIBRATION, f, MORNING, 2, zones_broken) for f in FORMS),
        *((PLANNED, f, AFTERNOON, 0, others) for f in FORMS),
        (BRIDGE, X1_FORM, NIGHT, 0, of_x1),
        *((RANDOM, f, NIGHT, 3, None) for f in FORMS),
        *((LIMIT, f, AFTERNOON, 0, calm) for f in FORMS),
        (BRIDGE, X1_FORM, MORNING, 0, None),
    ]
    flights = []
    numbers: dict[str, int] = {}
    for i, (block, form, period, zones, kinds) in enumerate(rows):
        if form != IRREGULAR:
            numbers[block] = numbers.get(block, 0) + 1
        name = _name(block, numbers[block], "")
        flights.append(
            FlightPlan(
                _name(block, numbers[block], form),
                *(1 + i // 5, block, form, period, zones),
                *(kinds, name, derive(master, f"x1b/flight/{name}")),
                TARGETS[2] if block == LIMIT else None,
            )
        )
    return tuple(flights)
