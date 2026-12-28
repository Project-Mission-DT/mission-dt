"""What the vehicles of one flight of X1 do, drawn from the seed.

Each of the three groups moves north at 1 m/s inside its sector:

- ``boat1`` leads, on the axis of the sector;
- ``boat2`` and ``quad3`` follow a configured path with one bend;
- ``quad1`` may pass a survey point; when its battery gets low it goes to
  base A, or to base B if it passed the survey point;
- ``quad2`` visits a place inside a time window.

In the *planned* block a group has one violation of the catalogue
(:data:`KINDS`), or none and one or two short departures that the
tolerances allow. In the *random* block the vehicles wander: the ranges
are in :data:`WANDER`, no violation is asked for, and the judge finds what
happened.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from .draw import Draw
from .moves import Aim, Itinerary, Place, Speeds, at_height, fixed, plus

DURATION_S = 300.0
END_S = DURATION_S + 2.0
"""The tracks go on for as long as the vehicles are recorded."""

GROUPS = {"g1": -500.0, "g2": 0.0, "g3": 500.0}
"""Center of the sector of each group, in metres east."""

HEIGHTS_M = (25.0, 40.0, 55.0)
LOW_VOLTS = 14.0
SURVEY = (-95.0, -70.0)
BASES = {"a": (-95.0, 60.0), "b": (-95.0, 125.0)}
VISIT = (95.0, 20.0)
HALF_M = 20.0
"""Half side of the survey point, the bases and the place to visit."""

ROW_S = {"boat1": 1.0, "boat2": 1.0, "quad1": 0.5, "quad2": 0.5, "quad3": 0.5}
BOATS = ("boat1", "boat2")
QUADS = ("quad1", "quad2", "quad3")

KINDS = {
    "apart-slow": "keep-apart",
    "apart-crossing": "keep-apart",
    "area-stays-out": "area",
    "area-returns": "area",
    "path-drift": "path",
    "path-wrong-way": "path",
    "altitude-high": "altitude",
    "altitude-low": "altitude",
    "formation-behind": "formation",
    "formation-ahead": "formation",
    "formation-close": "formation",
    "formation-away": "formation",
    "visit-early": "visit",
    "visit-late": "visit",
    "visit-never": "visit",
    "battery-late": "battery",
    "battery-never": "battery",
    "battery-wrong-place": "battery",
}
"""The 18 kinds of violation (decision D153) and the objective of each."""

SHORT = ("path-short", "formation-short")
"""Short departures that the tolerances allow (decision D151)."""

FAST = Speeds(7.0)
"""Usual speed of a planned detour, inside the group.

With the movement of the group and a wind of 8 m/s, it still stays near
the 15 m/s that the simulated quadcopter reaches through the air.
"""

CALM = Speeds(5.0)
BOAT = Speeds(1.0, acceleration_mps2=0.15)


@dataclass(frozen=True)
class Wander:
    """Ranges of the random block; every draw is uniform in its range."""

    events: tuple[int, ...] = (0, 0, 1, 1, 2)
    pause_s: tuple[float, float] = (5.0, 150.0)
    hold_s: tuple[float, float] = (0.0, 60.0)
    stays_behind: float = 0.3
    quad_far_m: tuple[float, float] = (0.0, 220.0)
    quad_speed_mps: tuple[float, float] = (2.0, 8.0)
    quad_new_altitude: float = 0.4
    quad_altitude_m: tuple[float, float] = (3.0, 90.0)
    boat_far_m: tuple[float, float] = (0.0, 40.0)
    boat_speed_mps: tuple[float, float] = (0.4, 1.0)
    survey: float = 0.5
    visit: float = 0.85
    visit_s: tuple[float, float] = (100.0, 230.0)
    low_battery_s: tuple[float, float] = (90.0, 240.0)
    answers: float = 0.9
    answer_delay_s: tuple[float, float] = (0.0, 90.0)
    right_base: float = 0.8


WANDER = Wander()

WIND_MPS = (0.0, 8.0)
WIND_TURBULENCE = (0.0, 1.0)
CURRENT_MPS = (0.0, 0.5)
"""Wind and water current of each flight, in both blocks (D175)."""

DURING_OUTAGE = 2.0 / 3.0
OUTAGE_SHARE = (0.1, 0.9)
OUTAGE_START_S = (20.0, 275.0)


def _boat_lane(t: float) -> Place:
    y = t - 135.0
    return 40.0 + min(40.0, max(0.0, y - 20.0)), y, 0.0


def _quad_lane(t: float) -> Place:
    y = t - 110.0
    return -min(35.0, max(0.0, y + 20.0)), y, 0.0


def _lead(t: float) -> Place:
    return 0.0, t - 150.0, 0.0


@dataclass
class Group:
    """One group while its flight is being written."""

    draw: Draw
    paths: dict[str, Itinerary] = field(default_factory=dict)
    usual: dict[str, Aim] = field(default_factory=dict)
    low_at: float = 0.0
    about: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        heights = self.draw.shuffled(HEIGHTS_M)
        self.usual = {"boat1": _lead, "boat2": _boat_lane}
        places: tuple[Aim, ...] = (
            lambda t: (-45.0, t - 175.0, 0.0),
            lambda t: (45.0, t - 175.0, 0.0),
            _quad_lane,
        )
        for quad, place, height in zip(QUADS, places, heights, strict=True):
            self.usual[quad] = self._weave(plus(place, 0.0, 0.0, height))
        self.paths = {name: Itinerary(a) for name, a in self.usual.items()}

    def _weave(self, aim: Aim) -> Aim:
        """Sweep a little from side to side, as in a survey."""
        width = self.draw.between(2.0, 6.0)
        period = self.draw.between(14.0, 24.0)
        phase = self.draw.between(0.0, 2.0 * math.pi)

        def sweep(t: float) -> Place:
            x, y, z = aim(t)
            return (
                x + width * math.sin(2.0 * math.pi * t / period + phase),
                y,
                z,
            )

        return sweep

    # ------------------------------------------------------------ moves
    def go(
        self, name: str, aim: Aim, start: float, speeds: Speeds = FAST
    ) -> float:
        """Move a vehicle to an aim; returns the time of arrival."""
        return self.paths[name].go(aim, start, speeds)

    def home(self, name: str, start: float, speeds: Speeds = FAST) -> float:
        """Send a vehicle back to its usual place."""
        return self.paths[name].go(self.usual[name], start, speeds)

    def detour(
        self,
        name: str,
        aim: Aim,
        start: float,
        hold_s: float,
        speeds: Speeds = FAST,
        back: Speeds | None = None,
    ) -> float:
        """Go to an aim, stay with it and return; gives the end."""
        arrival = self.go(name, aim, start, speeds)
        return self.home(name, arrival + hold_s, back or speeds)

    def height(self, name: str) -> float:
        """Usual altitude of a vehicle."""
        return self.usual[name](0.0)[2]

    def beside_leader(
        self, name: str, east: float, north: float, drift: float = 0.0
    ) -> Aim:
        """Aim in the frame of the group, at the usual altitude."""
        z = self.height(name)
        return lambda t: (
            east + drift * t,
            _lead(t)[1] + north,
            z,
        )

    # --------------------------------------------------- usual tasks
    def survey(self) -> None:
        """Quad 1 passes the survey point."""
        z = self.height("quad1")
        start = self.draw.between(30.0, 60.0)
        aim = fixed((*SURVEY, z))
        self.detour("quad1", aim, start, self.draw.between(2.0, 10.0))

    def visit(self, arrival: float, hold_s: float) -> None:
        """Quad 2 goes to the place to visit and returns."""
        z = self.height("quad2")
        aim = fixed(
            (
                VISIT[0] + self.draw.between(-5.0, 5.0),
                VISIT[1] + self.draw.between(-5.0, 5.0),
                z,
            )
        )
        path = self.paths["quad2"]
        path.reach(aim, arrival, FAST)
        self.home("quad2", path.free_at + hold_s, CALM)

    def usual_visit(self) -> None:
        """Quad 2 visits the place inside the time window."""
        free = self.paths["quad2"].free_at
        arrival = max(self.draw.between(132.0, 162.0), free + 30.0)
        self.visit(min(arrival, 172.0), self.draw.between(4.0, 12.0))

    def right_base(self) -> str:
        """Tell the base that the rule asks for, from what quad 1 did."""
        place = self.paths["quad1"].place
        for i in range(round(self.low_at * 10) + 1):
            x, y, _ = place(i / 10)
            if abs(x - SURVEY[0]) <= HALF_M and abs(y - SURVEY[1]) <= HALF_M:
                return "b"
        return "a"

    def battery(self, start: float, base: str) -> None:
        """Quad 1 leaves for a base and stays there."""
        z = self.height("quad1")
        x, y = BASES[base]
        if base == "b":  # around base A, not over it
            start = self.go("quad1", fixed((-55.0, y, z)), start)
        aim = fixed(
            (
                x + self.draw.between(-5.0, 5.0),
                y + self.draw.between(-5.0, 5.0),
                z,
            )
        )
        self.go("quad1", aim, start)

    def low_battery(self, low: float = 150.0, high: float = 210.0) -> None:
        """Draw when the battery of quad 1 gets low, after its detours."""
        free = self.paths["quad1"].free_at
        self.low_at = max(self.draw.between(low, high), free + 2.0)

    def usual_battery(self) -> None:
        """Quad 1 answers the low battery in time, at the right base."""
        self.low_battery()
        start = self.low_at + self.draw.between(3.0, 9.0)
        self.battery(start, self.right_base())


def _start(draw: Draw, low: float, high: float) -> float:
    return draw.between(low, max(low, high))


# ------------------------------------------------- the 18 violations
def _partner(g: Group, mover: str) -> str:
    return g.draw.one_of([q for q in QUADS if q != mover])


def _apart_slow(g: Group) -> None:
    mover = g.draw.one_of(("quad1", "quad2"))
    partner = _partner(g, mover)
    far, angle = g.draw.between(1.5, 6.0), g.draw.between(0.0, 2.0 * math.pi)
    aim = plus(g.usual[partner], far * math.cos(angle), far * math.sin(angle))
    # both vehicles must be free: the partner has tasks from 115 s on
    start = _start(g.draw, 5.0, 20.0)
    speeds = Speeds(g.draw.between(4.0, 6.0))
    hold = g.draw.between(12.0, 35.0)
    g.detour(mover, aim, start, hold, speeds, back=FAST)


def _apart_crossing(g: Group) -> None:
    mover = g.draw.one_of(("quad1", "quad2"))
    partner = _partner(g, mover)
    level = at_height(g.usual[mover], g.height(partner))
    latest = 20.0 if partner != "quad3" else 40.0
    if mover == "quad2":
        latest = 8.0  # it must be back in time for its visit
    start = _start(g.draw, 5.0, latest)
    ready = g.go(mover, level, start)
    # The far point is as far behind the partner as the start is before
    # it, so the mover is halfway, and fastest, when it passes.
    aside = g.draw.between(1.0, 4.0) * g.draw.one_of((-2.0, 2.0))
    middle = ready + 18.0
    a, b = level(middle), g.usual[partner](middle)
    east, north = b[0] - a[0], b[1] - a[1]
    way = math.hypot(east, north)
    beyond = plus(
        g.usual[partner],
        east - aside * north / way,
        north + aside * east / way,
    )
    arrival = g.go(mover, beyond, ready + 1.0, FAST)
    side = at_height(beyond, g.height(mover))
    arrival = g.go(mover, side, arrival)
    g.home(mover, arrival)


def _beside_area(g: Group, mover: str, deep: tuple[float, float]) -> Aim:
    side = -1.0 if mover == "quad1" else 1.0
    return g.beside_leader(
        mover,
        side * (160.0 + g.draw.between(*deep)),
        g.draw.between(-15.0, 15.0),
    )


def _window(g: Group, mover: str, needs_s: float) -> float:
    """Start of a detour that fits before or after the tasks of a quad."""
    if mover == "quad1":
        return _start(g.draw, 8.0, 210.0 - needs_s)
    if g.draw.chance(0.5) and needs_s <= 125.0:
        return _start(g.draw, 8.0, 135.0 - needs_s)
    g.usual_visit()
    low = g.paths["quad2"].free_at + 1.0
    return _start(g.draw, low, 298.0 - needs_s)


def _area_stays_out(g: Group) -> None:
    mover = g.draw.one_of(("quad1", "quad2"))
    aim = _beside_area(g, mover, (5.0, 9.0))
    hold = g.draw.between(25.0, 55.0)
    g.detour(mover, aim, _window(g, mover, hold + 50.0), hold)


def _area_returns(g: Group) -> None:
    mover = g.draw.one_of(("quad1", "quad2"))
    aim = _beside_area(g, mover, (4.0, 9.0))
    hold = g.draw.between(0.0, 3.0)
    g.detour(mover, aim, _window(g, mover, hold + 50.0), hold)


def _path_drift(g: Group) -> None:
    if g.draw.chance(0.5):
        aim = plus(g.usual["boat2"], g.draw.between(28.0, 34.0), 0.0)
        speeds = Speeds(g.draw.between(0.7, 1.0), acceleration_mps2=0.15)
        hold = g.draw.between(5.0, 15.0)
        start = g.draw.between(3.0, 10.0)
        if g.draw.chance(0.5):  # after the bend, until the end
            start, hold = g.draw.between(196.0, 205.0), 60.0
        g.detour("boat2", aim, start, hold, speeds)
        return
    east = g.draw.between(27.0, 34.0) * g.draw.one_of((-1.0, 1.0))
    aim = plus(g.usual["quad3"], east, 0.0)
    speeds = Speeds(g.draw.between(2.0, 4.0))
    hold = g.draw.between(14.0, 30.0)
    start = g.draw.between(3.0, 12.0)
    if g.draw.chance(0.7):
        start = g.draw.between(127.0, 225.0)
    g.detour("quad3", aim, start, hold, speeds)


def _path_wrong_way(g: Group) -> None:
    early = g.draw.chance(0.5)
    if g.draw.chance(0.5):
        path, bend = "boat2", 155.0
        speeds, after = BOAT, 40.0
        before = _start(g.draw, 5.0, 60.0)
        back = g.draw.between(215.0, 240.0)
    else:
        path, bend = "quad3", 90.0
        speeds, after = Speeds(3.0), -35.0
        before = _start(g.draw, 5.0, 45.0)
        back = g.draw.between(145.0, 200.0)
    usual = _boat_lane if path == "boat2" else _quad_lane
    x0 = usual(0.0)[0]
    x = x0 + after if early else x0
    if path == "quad3" and not early and g.draw.chance(0.5):
        x = x0 - after  # turns to the other side
    z = g.height(path)

    def lane(t: float) -> Place:
        return x, usual(t)[1], z

    if early:  # turns before the bend, and meets the path after it
        g.go(path, lane, before, speeds)
        g.home(path, bend + 45.0, speeds)
    else:
        g.go(path, lane, bend, speeds)
        g.home(path, back, speeds)


def _altitude(g: Group, height: float) -> None:
    mover = g.draw.one_of(QUADS)
    aim = at_height(g.usual[mover], height)
    hold = g.draw.between(5.0, 25.0)
    path = g.paths[mover]
    climb = path.seconds(aim, 0.0, FAST)
    low = height < g.height(mover)
    back = climb * (1.2 / 1.8 if low else 1.8 / 1.2)
    if mover == "quad3":
        start = _start(g.draw, 5.0, 285.0 - climb - hold)
    else:
        start = _window(g, mover, climb + hold + back + 5.0)
        start = max(start, path.free_at)
    g.detour(mover, aim, start, hold)


def _altitude_high(g: Group) -> None:
    _altitude(g, g.draw.between(73.0, 82.0))


def _altitude_low(g: Group) -> None:
    _altitude(g, g.draw.between(5.0, 9.0))


def _formation_behind(g: Group) -> None:
    mover = g.draw.one_of(("quad1", "quad2"))
    side = -1.0 if mover == "quad1" else 1.0
    aim = g.beside_leader(
        mover, side * g.draw.between(30.0, 60.0), -g.draw.between(191.0, 197.0)
    )
    hold = g.draw.between(22.0, 38.0)
    start = g.draw.between(108.0, 118.0)
    if mover == "quad2":
        g.usual_visit()
        start = g.paths[mover].free_at + g.draw.between(1.0, 20.0)
    g.detour(mover, aim, start, hold)


def _formation_ahead(g: Group) -> None:
    mover = g.draw.one_of(("quad1", "quad2"))
    side = -1.0 if mover == "quad1" else 1.0
    aim = g.beside_leader(
        mover, side * g.draw.between(45.0, 70.0), g.draw.between(191.0, 197.0)
    )
    hold = g.draw.between(22.0, 38.0)
    late = 155.0 - hold - 45.0 if mover == "quad1" else 10.0
    g.detour(mover, aim, _start(g.draw, 5.0, late), hold)


def _formation_close(g: Group) -> None:
    hold = g.draw.between(22.0, 38.0)
    if g.draw.chance(0.5):
        start = _start(g.draw, 3.0, 30.0)
        leader = plus(_lead, g.draw.between(21.0, 24.0), 0.0)
        arrival = g.go("boat1", leader, start, BOAT)
        g.home("boat1", arrival + hold, BOAT)
        g.go("boat2", plus(_boat_lane, 0.0, -15.0), start, BOAT)
        g.home("boat2", arrival + hold, BOAT)
        return
    mover = g.draw.one_of(("quad1", "quad2"))
    height = g.draw.between(17.5, 19.5)

    def over(t: float) -> Place:
        x, y, _ = _lead(t)
        return x, y, height

    start = _start(g.draw, 5.0, 60.0 if mover == "quad1" else 20.0)
    g.detour(mover, over, start, hold, CALM)


def _formation_away(g: Group) -> None:
    # quad 2 would pass over its place to visit
    hold = g.draw.between(22.0, 38.0)
    ahead = g.draw.chance(0.5)
    start = g.draw.between(*((5.0, 100.0) if ahead else (75.0, 110.0)))
    north = g.draw.between(151.0, 157.0) * (1.0 if ahead else -1.0)
    # it goes on moving away, sideways, while the group moves north
    pace = -0.4
    east = -g.draw.between(120.0, 126.0) - pace * (start + 35.0)
    aim = g.beside_leader("quad1", east, north, pace)
    g.detour("quad1", aim, start, hold)


def _visit_early(g: Group) -> None:
    arrival = g.draw.between(106.0, 117.0)
    g.visit(arrival, g.draw.between(124.0, 134.0) - arrival)


def _visit_late(g: Group) -> None:
    g.visit(g.draw.between(193.0, 235.0), g.draw.between(4.0, 12.0))


def _visit_never(g: Group) -> None:
    if g.draw.chance(0.5):
        short = (
            VISIT[0] - HALF_M - g.draw.between(13.0, 18.0),
            VISIT[1],
            g.height("quad2"),
        )
        start = g.draw.between(125.0, 150.0)
        g.detour("quad2", fixed(short), start, g.draw.between(4.0, 12.0))


def _battery_late(g: Group) -> None:
    g.low_battery(150.0, 190.0)
    g.battery(g.low_at + g.draw.between(60.0, 85.0), g.right_base())


def _battery_never(g: Group) -> None:
    g.low_battery()


def _battery_wrong_place(g: Group) -> None:
    g.low_battery()
    wrong = "a" if g.right_base() == "b" else "b"
    g.battery(g.low_at + g.draw.between(3.0, 9.0), wrong)


VIOLATIONS: Mapping[str, Callable[[Group], None]] = {
    "apart-slow": _apart_slow,
    "apart-crossing": _apart_crossing,
    "area-stays-out": _area_stays_out,
    "area-returns": _area_returns,
    "path-drift": _path_drift,
    "path-wrong-way": _path_wrong_way,
    "altitude-high": _altitude_high,
    "altitude-low": _altitude_low,
    "formation-behind": _formation_behind,
    "formation-ahead": _formation_ahead,
    "formation-close": _formation_close,
    "formation-away": _formation_away,
    "visit-early": _visit_early,
    "visit-late": _visit_late,
    "visit-never": _visit_never,
    "battery-late": _battery_late,
    "battery-never": _battery_never,
    "battery-wrong-place": _battery_wrong_place,
}


# --------------------------------------- departures that are allowed
def _path_short(g: Group) -> None:
    east = g.draw.between(23.0, 26.0) * g.draw.one_of((-1.0, 1.0))
    aim = plus(g.usual["quad3"], east, 0.0)
    start = g.draw.between(5.0, 55.0)
    if g.draw.chance(0.7):
        start = g.draw.between(130.0, 260.0)
    g.detour("quad3", aim, start, g.draw.between(0.0, 1.0), Speeds(4.0))


def _formation_short(g: Group) -> None:
    east, reach = g.draw.between(45.0, 60.0), g.draw.between(186.5, 188.5)
    aim = g.beside_leader("quad1", -east, math.sqrt(reach**2 - east**2))
    start = _start(g.draw, 5.0, 60.0)
    g.detour("quad1", aim, start, g.draw.between(0.0, 1.0))


def _planned(g: Group, kind: str | None) -> None:
    """Write the usual tasks of the group around its violation."""
    g.about["kind"] = kind
    if kind is None:
        short = g.draw.one_of((SHORT[:1], SHORT[1:], SHORT))
        g.about["short"] = list(short)
        if "path-short" in short:
            _path_short(g)
        if "formation-short" in short:
            _formation_short(g)
    alone = kind is None or KINDS[kind] in ("path", "visit", "battery")
    if alone and g.paths["quad1"].free_at == 0 and g.draw.chance(0.5):
        g.survey()
    if kind is not None:
        VIOLATIONS[kind](g)
    if g.low_at == 0:
        g.usual_battery()
    if KINDS.get(kind or "") != "visit" and not _visits(g):
        g.usual_visit()


def _visits(g: Group) -> bool:
    """Tell whether quad 2 already has its visit."""
    place = g.paths["quad2"].place
    return any(
        abs(place(t)[0] - VISIT[0]) <= 6.0
        and abs(place(t)[1] - VISIT[1]) <= 6.0
        for t in range(120, 181)
    )


# ------------------------------------------------- the random block
def _wander(g: Group) -> None:
    draw, w = g.draw, WANDER
    g.about["kind"] = "random"
    tasks_at: dict[str, float] = {}
    if draw.chance(w.survey):
        g.survey()
    g.low_at = draw.between(*w.low_battery_s)
    tasks_at["quad1"] = g.low_at + draw.between(*w.answer_delay_s)
    visit_at = draw.between(*w.visit_s)
    tasks_at["quad2"] = visit_at - 35.0
    for name in (*BOATS, *QUADS):
        moves = draw.one_of(w.events)
        for _ in range(moves):
            _wander_once(g, name, tasks_at.get(name, END_S))
    if draw.chance(w.visit):
        free = g.paths["quad2"].free_at
        g.visit(max(visit_at, free + 35.0), draw.between(2.0, 20.0))
    if draw.chance(w.answers):
        right = g.right_base()
        other = "a" if right == "b" else "b"
        base = right if draw.chance(w.right_base) else other
        start = max(tasks_at["quad1"], g.paths["quad1"].free_at)
        g.battery(start, base)


def _wander_once(g: Group, name: str, until: float) -> None:
    draw, w = g.draw, WANDER
    path = g.paths[name]
    start = path.free_at + draw.between(*w.pause_s)
    if start >= until:
        return
    boat = name in BOATS
    far = draw.between(*(w.boat_far_m if boat else w.quad_far_m))
    angle = draw.between(0.0, 2.0 * math.pi)
    aim = plus(g.usual[name], far * math.cos(angle), far * math.sin(angle))
    speeds = Speeds(
        draw.between(*(w.boat_speed_mps if boat else w.quad_speed_mps)),
        acceleration_mps2=BOAT.acceleration_mps2 if boat else 1.5,
    )
    if not boat and draw.chance(w.quad_new_altitude):
        aim = at_height(aim, draw.between(*w.quad_altitude_m))
    if not boat and draw.chance(w.stays_behind):
        aim = fixed(aim(start))
    g.detour(name, aim, start, draw.between(*w.hold_s), speeds)


# ------------------------------------------------------- the flight
@dataclass(frozen=True)
class Scenario:
    """One flight, ready to be written to a tracks file.

    ``rows`` holds ``(time, east, north, altitude)`` of each vehicle and
    ``battery`` the voltage of each quadcopter over time. ``groups`` says
    what was planned, and ``conditions`` the parameters of the simulators.
    ``paths`` has the moves of each vehicle, in the frame of its group.
    """

    rows: Mapping[str, tuple[tuple[float, float, float, float], ...]]
    battery: Mapping[str, tuple[tuple[float, float], ...]]
    groups: Mapping[str, Mapping[str, Any]]
    conditions: Mapping[str, Mapping[str, float]]
    paths: Mapping[str, Itinerary] = field(default_factory=dict, compare=False)

    def to_toml(self) -> str:
        """Tracks file of the flight (``mission_dt.sitl.plan``)."""
        lines = ["# Tracks of one flight of X1, written by its scenario.\n"]
        for name, rows in self.rows.items():
            lines.append(f"[tracks.{name}]")
            if name in self.battery:
                pairs = ", ".join(
                    f"[{t:g}, {v:.4f}]" for t, v in self.battery[name]
                )
                lines.append(f"signals.battery = [{pairs}]")
            lines.append("rows = [")
            lines += [
                f"    [{t:g}, {x:.3f}, {y:.3f}, {z:.3f}],"
                for t, x, y, z in rows
            ]
            lines.append("]\n")
        return "\n".join(lines)


def _volts(
    draw: Draw, low_at: float | None
) -> tuple[tuple[float, float], ...]:
    first = draw.between(15.8, 16.6)
    if low_at is None:
        return ((0.0, first), (END_S, first - draw.between(0.5, 1.2)))
    slope = (first - LOW_VOLTS) / low_at
    return ((0.0, first), (END_S, first - slope * END_S))


def _outage(draw: Draw) -> dict[str, float | bool]:
    """Where the outage of the group falls, for the analysis.

    During the outage, the violation starts after ``share`` of it,
    whatever its length. Otherwise the outage starts at ``start_s``.
    """
    during = draw.chance(DURING_OUTAGE)
    share = draw.between(*OUTAGE_SHARE)
    start = draw.between(*OUTAGE_START_S)
    return {
        "during_violation": during,
        "share": round(share, 4),
        "start_s": round(start, 2),
    }


def _conditions(draw: Draw) -> dict[str, dict[str, float]]:
    return {
        "surface": {
            "SIM_TIDE_SPEED": round(draw.between(*CURRENT_MPS), 2),
            "SIM_TIDE_DIR": round(draw.between(0.0, 359.0)),
        },
        "aerial": {
            "SIM_WIND_SPD": round(draw.between(*WIND_MPS), 1),
            "SIM_WIND_DIR": round(draw.between(0.0, 359.0)),
            "SIM_WIND_TURB": round(draw.between(*WIND_TURBULENCE), 1),
            "SIM_WIND_T": 1,
        },
    }


def scenario(seed: int, kinds: Sequence[str | None] | None) -> Scenario:
    """Write one flight.

    ``kinds`` gives the violation of each group, or None for a group
    without one; without ``kinds`` the flight is one of the random block.
    """
    draw = Draw(seed)
    rows: dict[str, tuple[tuple[float, float, float, float], ...]] = {}
    battery: dict[str, tuple[tuple[float, float], ...]] = {}
    groups: dict[str, dict[str, Any]] = {}
    paths: dict[str, Itinerary] = {}
    for i, (group, center) in enumerate(GROUPS.items()):
        g = Group(draw)
        if kinds is None:
            _wander(g)
        else:
            _planned(g, kinds[i])
        groups[group] = {
            **g.about,
            "low_battery_s": round(g.low_at, 2),
            "outage": _outage(draw),
        }
        for name, path in g.paths.items():
            step = ROW_S[name]
            times = [k * step for k in range(round(END_S / step) + 1)]
            places = [(t, *path.place(t)) for t in times]
            paths[f"{group}-{name}"] = path
            rows[f"{group}-{name}"] = tuple(
                (t, center + x, y, z) for t, x, y, z in places
            )
            if name in QUADS:
                low_at = g.low_at if name == "quad1" else None
                battery[f"{group}-{name}"] = _volts(draw, low_at)
    return Scenario(rows, battery, groups, _conditions(draw), paths)
