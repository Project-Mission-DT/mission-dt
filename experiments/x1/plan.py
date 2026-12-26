"""The flights of X1: how many, which violation in each, which session.

The numbers come from decisions D164 and D181. The 200 flights with the
independent models of the quadcopter are a campaign of their own, when
the models exist.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .draw import Draw, derive
from .scenario import GROUPS, KINDS

CALIBRATION = "calibration"
PLANNED = "planned"
RANDOM = "random"

Kinds = tuple[str | None, ...]


@dataclass(frozen=True)
class Size:
    """How many flights a campaign has, and how they are flown.

    The calibration flights are half planned and half random. Part of the
    planned flights has no violation, only departures that are allowed.
    """

    calibration: int = 100
    planned: int = 500
    random: int = 500
    calm_share: float = 0.2
    session: int = 100
    together: int = 6
    together_slow: int = 4


FULL = Size()
REHEARSAL = Size(calibration=6, planned=3, random=3, session=6)
"""Two short sessions, to see that everything works on a computer."""


@dataclass(frozen=True)
class FlightPlan:
    """One flight: its name, its block and its violations."""

    id: str
    session: int
    block: str
    kinds: Kinds | None
    seed: int


def assign_kinds(flights: int, calm_share: float, draw: Draw) -> list[Kinds]:
    """Share the 18 kinds out among the groups of the planned flights.

    Every kind gets the same number of groups, give or take one.
    """
    calm = round(flights * calm_share)
    slots = (flights - calm) * len(GROUPS)
    names = list(KINDS)
    whole, rest = divmod(slots, len(names))
    pool = draw.shuffled(names * whole + draw.shuffled(names)[:rest])
    size = len(GROUPS)
    with_violations: list[Kinds] = [
        tuple(pool[i : i + size]) for i in range(0, slots, size)
    ]
    none: Kinds = (None,) * size
    return draw.shuffled([*with_violations, *[none] * calm])


def flights_of(master: str, size: Size = FULL) -> tuple[FlightPlan, ...]:
    """Every flight of a campaign, in the order of the sessions."""
    half = size.calibration // 2
    kinds = assign_kinds(
        half, size.calm_share, Draw(derive(master, "kinds/calibration"))
    )
    first = _mixed(kinds, size.calibration - half)
    main = _mixed(
        assign_kinds(
            size.planned, size.calm_share, Draw(derive(master, "kinds"))
        ),
        size.random,
    )
    plans = []
    counts = {"c": 0, "p": 0, "r": 0}
    sessions = -(-len(first) // size.session)
    for block, group, offset in (
        (CALIBRATION, first, 1),
        ("", main, 1 + sessions),
    ):
        for i, item in enumerate(group):
            kind = block or (RANDOM if item is None else PLANNED)
            letter = kind[0]
            counts[letter] += 1
            name = f"{letter}-{counts[letter]:03d}"
            plans.append(
                FlightPlan(
                    id=name,
                    session=offset + i // size.session,
                    block=kind,
                    kinds=item,
                    seed=derive(master, f"flight/{name}"),
                )
            )
    return tuple(plans)


def _mixed(planned: Sequence[Kinds], random: int) -> list[Kinds | None]:
    """Alternate planned and random flights, as evenly as possible."""
    total = len(planned) + random
    result: list[Kinds | None] = []
    used = 0
    for i in range(total):
        if used < len(planned) and used * total <= i * len(planned):
            result.append(planned[used])
            used += 1
        else:
            result.append(None)
    return result
