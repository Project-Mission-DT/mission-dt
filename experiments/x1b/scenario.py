"""What the vehicles of one flight of X1b do, drawn from its seed.

The behaviour follows X1: the same five roles in each group and the same
18 kinds of violation, plus two for the forbidden areas. The groups now go
around an island, over water and land, and no vehicle is asked for more
than it can do in the mean wind of the flight.

A flight is kept only when its plan does what was asked: the planned
violation and no other, the boats always on water, and no vehicle that the
wind would leave behind. Otherwise it is drawn again, and the report says
how many were.
"""

from __future__ import annotations

import json
import math
import tomllib
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass, field
from typing import Any

from experiments.x1.draw import Draw, derive
from experiments.x1.moves import Aim, Itinerary, Place, Speeds, at_height, plus
from experiments.x1.scenario import (
    BOATS,
    HEIGHTS_M,
    LOW_VOLTS,
    QUADS,
    ROW_S,
    WANDER,
    Scenario,
)
from experiments.x1.scenario import KINDS as X1_KINDS
from mission_dt.mission import MissionSpec, parse_mission
from mission_dt.mission.geometry import Point, Region
from mission_dt.mission.judge import Truth, judge
from mission_dt.mission.reach import INFEASIBLE, Reach, check_tracks, worst
from mission_dt.record.format import TrueState
from mission_dt.sitl.environment import LAND, WATER, Environment, vector
from mission_dt.sitl.plan import TimedTrack, _at

from .course import FLIGHT, FORBIDS, NAVIGATION, Course, with_zone
from .mission import mission_text
from .shape import Shape, shape
from .weather import OVER_WATER, Weather, weather

DURATION_S = 300.0
END_S = DURATION_S + 2.0
GROUPS = ("g1", "g2", "g3")

KINDS = {**X1_KINDS, "zone-flight": "zone", "zone-navigation": "zone"}
"""The 20 kinds of violation and the objective of each one."""

ZONE_KINDS = {"zone-flight": FLIGHT, "zone-navigation": NAVIGATION}

CAPABILITY_MPS = {"aerial": 10.0, "surface": 2.0}
"""Speed that each simulated vehicle keeps: a quadcopter that leans 30
degrees through the air, and a boat through the water. Both were measured."""

LEAN_DEG = 30.0
BOAT = Speeds(0.8, acceleration_mps2=0.15)
BOAT_ROOM_M = 6.0
"""A planned boat never comes nearer to land than this."""

TRIES = 60
"""Behaviours tried in one weather before another weather is drawn."""

STEP_S = 0.5
FAIL = "not as planned"
AGROUND = "a boat too near to land"
WINDY = "a gust above the limit of the campaign"
BEHIND = "refused by the check of the routes"
LATE = "a task without enough time"


def _aim(place: Callable[[float], Point], z: float = 0.0) -> Aim:
    def aim(t: float) -> Place:
        x, y = place(t)
        return x, y, z

    return aim


def _still(point: Point, z: float) -> Aim:
    return lambda _t: (*point, z)


@dataclass
class Group:
    """One group while its flight is being written."""

    course: Course
    draw: Draw
    fast: Speeds
    paths: dict[str, Itinerary] = field(default_factory=dict)
    usual: dict[str, Aim] = field(default_factory=dict)
    low_at: float = 0.0
    about: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        c, draw = self.course, self.draw
        self.places = c.places()
        heights = draw.shuffled(HEIGHTS_M)
        room = min(c.shore_room(t) for t in range(0, 301, 30))
        outs = [draw.between(42.0, max(44.0, room - 6.0)) for _ in range(2)]
        ahead = math.radians(4.0)
        lanes: dict[str, Callable[[float], Point]] = {
            "quad1": lambda t: c.beside(t, outs[0], -32.0),
            "quad2": lambda t: c.beside(t, outs[1], 32.0),
            "quad3": lambda t: c.quad(c.local_at(t) + ahead),
        }
        self.usual = {
            "boat1": _aim(lambda t: c.leader(c.local_at(t))),
            "boat2": _aim(lambda t: c.boat(c.local_at(t) + ahead)),
        }
        for (name, lane), z in zip(lanes.items(), heights, strict=True):
            self.usual[name] = self._weave(_aim(lane, z))
        self.paths = {name: Itinerary(a) for name, a in self.usual.items()}

    def _weave(self, aim: Aim) -> Aim:
        """Sweep a little from side to side, as in a survey."""
        width = self.draw.between(1.0, 3.0)
        period = self.draw.between(14.0, 24.0)
        phase = self.draw.between(0.0, 2.0 * math.pi)

        def sweep(t: float) -> Place:
            x, y, z = aim(t)
            far = math.hypot(x, y)
            out = width * math.sin(2.0 * math.pi * t / period + phase)
            return x * (1 + out / far), y * (1 + out / far), z

        return sweep

    # ------------------------------------------------------------ moves
    def go(
        self, name: str, aim: Aim, start: float, speeds: Speeds | None = None
    ) -> float:
        """Move a vehicle to an aim; returns the time of arrival."""
        return self.paths[name].go(aim, start, speeds or self.fast)

    def home(
        self, name: str, start: float, speeds: Speeds | None = None
    ) -> float:
        """Send a vehicle back to its usual place."""
        return self.go(name, self.usual[name], start, speeds)

    def detour(
        self,
        name: str,
        aim: Aim,
        start: float,
        hold_s: float,
        speeds: Speeds | None = None,
    ) -> float:
        """Go to an aim, stay with it and return; gives the end."""
        arrival = self.go(name, aim, start, speeds)
        return self.home(name, arrival + hold_s, speeds)

    def height(self, name: str) -> float:
        """Usual altitude of a vehicle."""
        return self.usual[name](0.0)[2]

    def slower(self, speed: float) -> Speeds:
        """Speeds below those that the wind allows."""
        return Speeds(min(speed, self.fast.level_mps))

    def at_distance(
        self, name: str, far: float, out_deg: float, pace: float = 0.0
    ) -> Aim:
        """Aim at a distance from the leader, in a direction.

        ``out_deg`` is 0 outwards, 90 ahead and -90 behind.
        """
        z, a = self.height(name), math.radians(out_deg)

        def aim(t: float) -> Place:
            d = far + pace * t
            c = self.course
            return (*c.beside(t, d * math.cos(a), d * math.sin(a)), z)

        return aim

    def outwards(self, name: str, far: float) -> Aim:
        """Aim beside the usual place, away from the centre."""
        usual = self.usual[name]

        def aim(t: float) -> Place:
            x, y, z = usual(t)
            r = math.hypot(x, y)
            return x * (1 + far / r), y * (1 + far / r), z

        return aim

    def near_place(self, place: str, z: float) -> Aim:
        """Aim near the middle of one of the places on land."""
        x, y = self.places[place]
        dx, dy = (self.draw.between(-3.0, 3.0) for _ in range(2))
        return _still((x + dx, y + dy), z)

    # --------------------------------------------------- usual tasks
    def survey(self) -> None:
        """Quad 1 passes the survey point."""
        start = self.draw.between(25.0, 50.0)
        aim = self.near_place("survey", self.height("quad1"))
        self.detour("quad1", aim, start, self.draw.between(2.0, 10.0))

    def visit(self, arrival: float, hold_s: float) -> None:
        """Quad 2 goes to the place to visit and returns."""
        path = self.paths["quad2"]
        aim = self.near_place("visit", self.height("quad2"))
        path.reach(aim, arrival, self.fast)
        self.home("quad2", path.free_at + hold_s)

    def usual_visit(self) -> None:
        """Quad 2 visits the place inside the time window."""
        free = self.paths["quad2"].free_at
        arrival = max(self.draw.between(132.0, 162.0), free + 30.0)
        self.visit(min(arrival, 172.0), self.draw.between(4.0, 12.0))

    def visits(self) -> bool:
        """Tell whether quad 2 already has its visit."""
        place, goal = self.paths["quad2"].place, self.places["visit"]
        return any(
            math.dist(place(t)[:2], goal) <= 6.0 for t in range(120, 181)
        )

    def right_base(self) -> str:
        """Tell the base that the rule asks for, from what quad 1 did."""
        region = Region("s", self.course.square(self.places["survey"]))
        place = self.paths["quad1"].place
        passed = any(
            region.margin(place(i / 5)[:2]) >= 0.0
            for i in range(round(self.low_at * 5) + 1)
        )
        return "b" if passed else "a"

    def battery(self, start: float, base: str) -> None:
        """Quad 1 leaves for a base and stays there."""
        aim = self.near_place(f"base-{base}", self.height("quad1"))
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

    def start(self, low: float, high: float) -> float:
        """Draw a start; ``low`` when there is no room."""
        return self.draw.between(low, max(low, high))

    def window(self, mover: str, needs_s: float) -> float:
        """Start of a detour that fits around the tasks of a quadcopter."""
        if mover == "quad1":
            return self.start(8.0, 205.0 - needs_s)
        if self.draw.chance(0.5) and needs_s <= 125.0:
            return self.start(8.0, 135.0 - needs_s)
        self.usual_visit()
        return self.start(self.paths["quad2"].free_at + 1.0, 298.0 - needs_s)


# ------------------------------------------------- the 20 violations
def _mover(g: Group) -> str:
    return g.draw.one_of(("quad1", "quad2"))


def _partner(g: Group, mover: str) -> str:
    return g.draw.one_of([q for q in QUADS if q != mover])


def _apart_slow(g: Group) -> None:
    mover = _mover(g)
    partner = _partner(g, mover)
    far, angle = g.draw.between(1.5, 6.0), g.draw.between(0.0, 2.0 * math.pi)
    aim = plus(g.usual[partner], far * math.cos(angle), far * math.sin(angle))
    speeds = g.slower(g.draw.between(4.0, 6.0))
    g.detour(mover, aim, g.start(5.0, 20.0), g.draw.between(12, 35), speeds)


def _apart_crossing(g: Group) -> None:
    mover = _mover(g)
    partner = _partner(g, mover)
    level = at_height(g.usual[mover], g.height(partner))
    ready = g.go(mover, level, g.start(5.0, 8.0 if mover == "quad2" else 25.0))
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
    arrival = g.go(mover, beyond, ready + 1.0)
    arrival = g.go(mover, at_height(beyond, g.height(mover)), arrival)
    g.home(mover, arrival)


def _area(g: Group, hold: float, far: tuple[float, float]) -> None:
    """Cross the nearer edge of the sector, into the next one."""
    mover = _mover(g)
    start = g.window(mover, hold + 60.0)
    ahead = start > 110.0
    r = math.hypot(*g.usual[mover](start)[:2]) + g.draw.between(-10.0, 20.0)
    point = g.course.beyond_edge(ahead, r, g.draw.between(*far))
    g.detour(mover, _still(point, g.height(mover)), start, hold)


def _area_stays_out(g: Group) -> None:
    _area(g, g.draw.between(25.0, 55.0), (5.0, 9.0))


def _area_returns(g: Group) -> None:
    _area(g, g.draw.between(0.0, 3.0), (4.0, 9.0))


def _path_drift(g: Group) -> None:
    if g.draw.chance(0.5):
        speeds = Speeds(g.draw.between(0.7, 1.0), acceleration_mps2=0.15)
        far = g.draw.between(24.0, 28.0) * g.draw.one_of((-1.0, 1.0))
        start = g.start(3.0, 180.0)
        hold = g.draw.between(12.0, 30.0)
        g.detour("boat2", g.outwards("boat2", far), start, hold, speeds)
        return
    far = g.draw.between(27.0, 34.0) * g.draw.one_of((-1.0, 1.0))
    speeds = g.slower(g.draw.between(2.0, 4.0))
    start, hold = g.start(3.0, 225.0), g.draw.between(14.0, 30.0)
    g.detour("quad3", g.outwards("quad3", far), start, hold, speeds)


def _path_wrong_way(g: Group) -> None:
    """Quad 3 changes lane before or after the step of its path."""
    c, z = g.course, g.height("quad3")
    early = g.draw.chance(0.5)
    ahead = math.radians(4.0)

    def lane(t: float) -> Place:
        local = c.local_at(t) + ahead
        r = c.quad_far(local, 1.0 if early else 0.0) - c.quad_bend(local)
        a = c.angle(local)
        return r * math.cos(a), r * math.sin(a), z

    speeds = g.slower(3.0)
    if early:
        g.go("quad3", lane, g.start(5.0, 70.0), speeds)
        g.home("quad3", 175.0, speeds)
    else:
        g.go("quad3", lane, 100.0, speeds)
        g.home("quad3", g.draw.between(185.0, 235.0), speeds)


def _altitude(g: Group, height: float) -> None:
    mover = g.draw.one_of(QUADS)
    aim = at_height(g.usual[mover], height)
    hold = g.draw.between(5.0, 25.0)
    path = g.paths[mover]
    climb = path.seconds(aim, 0.0, g.fast)
    if mover == "quad3":
        start = g.start(5.0, 285.0 - 2.5 * climb - hold)
    else:
        start = max(g.window(mover, 2.5 * climb + hold + 5.0), path.free_at)
    g.detour(mover, aim, start, hold)


def _altitude_high(g: Group) -> None:
    _altitude(g, g.draw.between(73.0, 82.0))


def _altitude_low(g: Group) -> None:
    _altitude(g, g.draw.between(5.0, 9.0))


def _far_from_leader(g: Group, ahead: bool) -> None:
    mover = _mover(g)
    side = g.draw.between(20.0, 60.0) * (1.0 if ahead else -1.0)
    aim = g.at_distance(mover, g.draw.between(191.0, 197.0), side)
    hold = g.draw.between(20.0, 32.0)
    if mover == "quad2" and not ahead:
        g.usual_visit()
        start = g.paths[mover].free_at + g.draw.between(1.0, 15.0)
    elif ahead:
        start = g.start(5.0, 40.0 if mover == "quad1" else 10.0)
    else:
        start = g.start(60.0, 110.0)
    g.detour(mover, aim, start, hold)


def _formation_behind(g: Group) -> None:
    _far_from_leader(g, ahead=False)


def _formation_ahead(g: Group) -> None:
    _far_from_leader(g, ahead=True)


def _formation_close(g: Group) -> None:
    hold = g.draw.between(22.0, 38.0)
    if g.draw.chance(0.5):
        near = g.draw.between(19.0, 22.0)

        def beside(t: float) -> Place:
            x, y, _ = g.usual["boat1"](t)
            u, v, _ = g.usual["boat2"](t)
            far = math.hypot(u - x, v - y)
            return x + (u - x) * near / far, y + (v - y) * near / far, 0.0

        speeds = Speeds(0.6, acceleration_mps2=0.15)
        g.detour("boat2", beside, g.start(3.0, 180.0), hold, speeds)
        return
    mover = _mover(g)
    lead = at_height(g.usual["boat1"], g.draw.between(17.5, 19.5))
    start = g.start(5.0, 60.0 if mover == "quad1" else 20.0)
    g.detour(mover, lead, start, hold, g.slower(5.0))


def _formation_away(g: Group) -> None:
    """Quad 1 goes on moving away from the leader."""
    pace = g.draw.between(0.3, 0.5)
    start = g.draw.between(5.0, 90.0)
    side = g.draw.between(-15.0, 15.0) + (-35.0 if start > 60.0 else 35.0)
    far = g.draw.between(189.0, 192.0) - pace * (start + 35.0)
    aim = g.at_distance("quad1", far, side, pace)
    g.detour("quad1", aim, start, g.draw.between(20.0, 34.0))


def _visit_early(g: Group) -> None:
    arrival = g.draw.between(106.0, 117.0)
    g.visit(arrival, g.draw.between(124.0, 134.0) - arrival)


def _visit_late(g: Group) -> None:
    g.visit(g.draw.between(193.0, 235.0), g.draw.between(4.0, 12.0))


def _visit_never(g: Group) -> None:
    if g.draw.chance(0.5):  # it turns back before the place
        x, y = g.places["visit"]
        share = 1.0 - g.draw.between(27.0, 32.0) / math.hypot(x, y)
        short = _still((x * share, y * share), g.height("quad2"))
        start = g.draw.between(125.0, 150.0)
        g.detour("quad2", short, start, g.draw.between(4.0, 12.0))


def _battery_late(g: Group) -> None:
    g.low_battery(150.0, 190.0)
    g.battery(g.low_at + g.draw.between(60.0, 85.0), g.right_base())


def _battery_never(g: Group) -> None:
    g.low_battery()


def _battery_wrong_place(g: Group) -> None:
    g.low_battery()
    wrong = "a" if g.right_base() == "b" else "b"
    g.battery(g.low_at + g.draw.between(3.0, 9.0), wrong)


def _zone_flight(g: Group) -> None:
    """Send a quadcopter into the area where flight is forbidden."""
    zone = g.course.zone
    assert zone is not None
    mover = _mover(g)
    x, y = zone.center
    deep = g.draw.between(6.0, min(18.0, zone.radius_m))
    turn = g.draw.between(-0.9, 0.9) + math.atan2(-y, -x)
    far = zone.radius_m - deep
    point = (x + far * math.cos(turn), y + far * math.sin(turn))
    hold = g.draw.between(0.0, 25.0)
    start = g.window(mover, hold + 60.0)
    g.detour(mover, _still(point, g.height(mover)), start, hold)


def _zone_navigation(g: Group) -> None:
    """Send the second boat through the area forbidden to boats."""
    zone, c = g.course.zone, g.course
    assert zone is not None
    angle = math.atan2(zone.center[1], zone.center[0])
    local = math.remainder((angle - c.middle) * c.turn, 2.0 * math.pi)
    passing = c.time_at(local - math.radians(4.0))
    aim = g.outwards("boat2", g.draw.between(14.0, 18.0))
    hold = g.draw.between(10.0, 30.0)
    way = g.paths["boat2"].seconds(aim, 0.0, BOAT)
    start = max(3.0, passing - way - hold / 2)
    g.detour("boat2", aim, start, hold, BOAT)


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
    "zone-flight": _zone_flight,
    "zone-navigation": _zone_navigation,
}


def _short(g: Group) -> None:
    """One or two short departures that the tolerances allow."""
    which = g.draw.one_of((("path",), ("formation",), ("path", "formation")))
    g.about["short"] = [f"{name}-short" for name in which]
    if "path" in which:
        far = g.draw.between(23.0, 26.0) * g.draw.one_of((-1.0, 1.0))
        g.detour(
            *("quad3", g.outwards("quad3", far), g.start(5.0, 250.0)),
            *(g.draw.between(0.0, 1.0), g.slower(4.0)),
        )
    if "formation" in which:
        far = g.draw.between(186.5, 188.5)
        aim = g.at_distance("quad1", far, g.draw.between(20.0, 50.0))
        g.detour("quad1", aim, g.start(5.0, 40.0), g.draw.between(0.0, 1.0))


def _planned(g: Group, kind: str | None) -> None:
    """Write the usual tasks of the group around its violation."""
    g.about["kind"] = kind
    if kind is None:
        _short(g)
    alone = kind is None or KINDS[kind] in ("path", "visit", "battery")
    if alone and g.paths["quad1"].free_at == 0 and g.draw.chance(0.5):
        g.survey()
    if kind is not None:
        VIOLATIONS[kind](g)
    if g.low_at == 0:
        g.usual_battery()
    if KINDS.get(kind or "") != "visit" and not g.visits():
        g.usual_visit()


# ------------------------------------------------- the random block
def _wander(g: Group) -> None:
    draw, w = g.draw, WANDER
    g.about["kind"] = "random"
    if draw.chance(w.survey):
        g.survey()
    g.low_at = draw.between(*w.low_battery_s)
    answer_at = g.low_at + draw.between(*w.answer_delay_s)
    visit_at = draw.between(*w.visit_s)
    until = {"quad1": answer_at, "quad2": visit_at - 35.0}
    for name in (*BOATS, *QUADS):
        for _ in range(draw.one_of(w.events)):
            _wander_once(g, name, until.get(name, END_S))
    if draw.chance(w.visit):
        free = g.paths["quad2"].free_at
        g.visit(max(visit_at, free + 35.0), draw.between(2.0, 20.0))
    if draw.chance(w.answers):
        right = g.right_base()
        base = right if draw.chance(w.right_base) else "ab"[right == "a"]
        g.battery(max(answer_at, g.paths["quad1"].free_at), base)


def _wander_once(g: Group, name: str, until: float) -> None:
    draw, w = g.draw, WANDER
    path = g.paths[name]
    start = path.free_at + draw.between(*w.pause_s)
    if start >= until:
        return
    if name in BOATS:
        far = draw.between(-1.0, 1.0) * w.boat_far_m[1]
        speeds = Speeds(
            draw.between(*w.boat_speed_mps), acceleration_mps2=0.15
        )
        aim = g.outwards(name, far)
    else:
        far, angle = draw.between(*w.quad_far_m), draw.between(0.0, 6.2831853)
        aim = plus(g.usual[name], far * math.cos(angle), far * math.sin(angle))
        speeds = g.slower(draw.between(*w.quad_speed_mps))
        if draw.chance(w.quad_new_altitude):
            aim = at_height(aim, draw.between(*w.quad_altitude_m))
        if draw.chance(w.stays_behind):
            aim = _still(aim(start)[:2], aim(start)[2])
    g.detour(name, aim, start, draw.between(*w.hold_s), speeds)


# ------------------------------------------------------- the flight
Rows = Mapping[str, tuple[tuple[float, float, float, float], ...]]


@dataclass(frozen=True)
class Planned:
    """A flight ready to be flown.

    ``mission`` is its mission file and ``about`` all that describes it:
    the place, the weather, the forbidden areas, the answer of the route
    check and how many plans were refused. It is kept in the record.
    """

    tracks: Scenario
    mission: str
    environment: Environment
    about: Mapping[str, Any]

    def scenario_text(self) -> str:
        """JSON text with the description and the environment."""
        content = {**self.about, "environment": asdict(self.environment)}
        return json.dumps(content, allow_nan=False)


def environment_of(
    place: Shape | None, w: Weather, over_water: float | None = None
) -> Environment:
    """Put the weather on a place; without one it is the same everywhere."""
    factor = OVER_WATER[w.period] if over_water is None else over_water
    return Environment(
        areas=place.areas() if place is not None else (),
        mean_mps=w.means(factor if place is not None else 1.0),
        wind_from_deg=w.wind_from_deg,
        gusts=w.gusts,
        turbulence=w.turbulence,
        current_mps=w.current_mps,
        current_from_deg=w.current_from_deg,
        leeway=w.leeway,
    )


def fast_speed(environment: Environment) -> float:
    """Highest speed of a detour that the mean wind leaves possible."""
    wind = max(environment.mean_mps.values())
    return min(7.0, max(2.5, CAPABILITY_MPS["aerial"] - 1.2 - wind))


def route_check(
    mission: MissionSpec, rows: Rows, environment: Environment
) -> dict[str, Reach]:
    """Answer whether the vehicles keep up with their tracks.

    It knows the mean wind and the strongest gust expected, not when the
    gusts come.
    """
    peak = max((g.peak_mps for g in environment.gusts), default=0.0)

    def air(_t: float, place: Point) -> tuple[Point, Point]:
        mean = environment.mean_mps[environment.surface(place)]
        came = environment.wind_from_deg
        return vector(mean, came), vector(max(mean, peak), came)

    def water(_t: float, _place: Point) -> tuple[Point, Point]:
        mean = environment.mean_mps[WATER]
        return (
            environment.water_velocity(mean),
            environment.water_velocity(max(mean, peak)),
        )

    return check_tracks(
        mission, rows, CAPABILITY_MPS, {"aerial": air, "surface": water}
    )


def ideal(
    mission: MissionSpec, rows: Rows, battery: Mapping[str, Any]
) -> dict[str, Truth]:
    """Judge the plan as if every vehicle followed its track exactly."""
    truth = {}
    origin = (mission.frame.lat_deg, mission.frame.lon_deg)
    times = [i * STEP_S for i in range(round((DURATION_S + 1.5) / STEP_S))]
    for name, track in rows.items():
        path = TimedTrack(track, origin, {})
        states = []
        for t in times:
            goal = path.goal(t)
            volts = battery.get(name)
            states.append(
                TrueState(
                    *(t, goal.lat, goal.lon, goal.altitude_m, 0.0),
                    *(goal.east_mps, goal.north_mps, goal.up_mps),
                    {"battery": _at(volts, t)[0][0]} if volts else {},
                )
            )
        truth[name] = states
    return judge(mission, truth, 0.0, max_gap_s=2 * STEP_S)


def broken(truths: Mapping[str, Truth]) -> set[tuple[str, str]]:
    """Group and type of each objective that was violated."""
    found = set()
    for name, truth in truths.items():
        for violation in truth.violations:
            group = violation.vehicles[0].partition("-")[0]
            kind = name.partition("-")[2] if name[0] == "g" else name
            found.add((group, "path" if kind.endswith("path") else kind))
    return found


def _volts(
    draw: Draw, low_at: float | None
) -> tuple[tuple[float, float], ...]:
    first = draw.between(15.8, 16.6)
    if low_at is None:
        return ((0.0, first), (END_S, first - draw.between(0.5, 1.2)))
    slope = (first - LOW_VOLTS) / low_at
    return ((0.0, first), (END_S, first - slope * END_S))


def _outage(draw: Draw) -> dict[str, float | bool]:
    """Where the outage of the group falls, as in X1."""
    return {
        "during_violation": draw.chance(2.0 / 3.0),
        "share": round(draw.between(0.1, 0.9), 4),
        "start_s": round(draw.between(20.0, 275.0), 2),
    }


def _courses(
    place: Shape,
    draw: Draw,
    zones: int,
    kinds: Sequence[str | None] | None,
) -> dict[str, Course]:
    """Share the place among the groups, and put the forbidden areas."""
    first, turn = draw.between(0.0, 2.0 * math.pi), draw.one_of((1, -1))
    planned = {
        g: ZONE_KINDS[k]
        for g, k in zip(GROUPS, kinds or (), strict=False)
        if k in ZONE_KINDS
    }
    others = draw.shuffled([g for g in GROUPS if g not in planned])
    chosen = [*planned, *others][:zones]
    courses = {}
    for i, group in enumerate(GROUPS):
        middle = first + turn * i * 2.0 * math.pi / 3.0
        course = Course(place, middle, turn, draw.chance(0.5))
        forbids = planned.get(group) or draw.one_of(FORBIDS)
        if group in chosen:
            course = with_zone(course, group, forbids, draw)
        courses[group] = course
    return courses


def _write(
    courses: Mapping[str, Course],
    draw: Draw,
    kinds: Sequence[str | None] | None,
    fast: float,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    rows: dict[str, Any] = {}
    battery: dict[str, Any] = {}
    groups: dict[str, Any] = {}
    for i, (group, course) in enumerate(courses.items()):
        g = Group(course, draw, Speeds(fast))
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
            rows[f"{group}-{name}"] = tuple((t, *path.place(t)) for t in times)
            if name in QUADS:
                low_at = g.low_at if name == "quad1" else None
                battery[f"{group}-{name}"] = _volts(draw, low_at)
    return rows, battery, groups


def _aground(place: Shape, rows: Rows) -> bool:
    """Tell whether a boat of the plan comes too near to land."""
    water = Region("water", place.water.line())
    island = Region("island", place.island.line())
    return any(
        water.margin((x, y)) < BOAT_ROOM_M
        or island.margin((x, y)) > -BOAT_ROOM_M
        for name, track in rows.items()
        if "boat" in name
        for _, x, y, _ in track[::5]
    )


def _describe(
    place: Shape,
    courses: Mapping[str, Course],
    w: Weather,
    checked: Mapping[str, Reach],
    groups: Mapping[str, Any],
) -> dict[str, Any]:
    zones = [c.zone for c in courses.values() if c.zone is not None]
    return {
        "place": place.describe(),
        "direction": "counter-clockwise"
        if courses["g1"].turn == 1
        else "clockwise",
        "sector_middles_deg": {
            g: round(math.degrees(c.middle) % 360.0, 2)
            for g, c in courses.items()
        },
        "forbidden_areas": [
            {
                "group": z.group,
                "forbids": [z.forbids],
                "center_m": [round(v, 2) for v in z.center],
                "radius_m": round(z.radius_m, 2),
                "from_s": None,
                "to_s": None,
            }
            for z in zones
        ],
        "weather": asdict(w),
        "check": {
            "answer": worst(checked),
            "vehicles": {n: asdict(r) for n, r in checked.items()},
        },
        "groups": groups,
        "profile": {
            "quadcopter_lean_deg": LEAN_DEG,
            "capability_mps": CAPABILITY_MPS,
        },
    }


def fixed_parameters(environment: Environment) -> dict[str, dict[str, float]]:
    """Parameters of the simulators that stay the same during the flight."""
    quiet = {"LOG_BACKEND_TYPE": 0}
    return {
        "surface": {**quiet},
        "aerial": {
            **quiet,
            "ATC_ANGLE_MAX": LEAN_DEG,
            "SIM_WIND_T": 1,
            "SIM_WIND_TURB": environment.turbulence,
            "SIM_WIND_SPD": environment.mean_mps[LAND],
            "SIM_WIND_DIR": environment.wind_from_deg,
        },
    }


def _attempt(
    form: str,
    seed: int,
    period: str,
    kinds: Sequence[str | None] | None,
    zones: int,
    round_: tuple[int, int],
) -> tuple[Planned | None, str]:
    """Try one weather and one behaviour; also says why it failed."""
    sky, behaviour = round_
    w, _ = weather(period, Draw(derive(str(seed), f"weather/{sky}")))
    place = shape(form, derive(str(seed), f"place/{sky}/{behaviour}"))
    draw = Draw(derive(str(seed), f"behaviour/{sky}/{behaviour}"))
    environment = environment_of(place, w)
    courses = _courses(place, draw, zones, kinds)
    try:
        rows, battery, groups = _write(
            courses, draw, kinds, fast_speed(environment)
        )
    except ValueError:  # a move would start before the last one ends
        return None, LATE
    if _aground(place, rows):
        return None, AGROUND
    text = mission_text(f"x1b-{form}", courses)
    mission = parse_mission(tomllib.loads(text))
    checked = route_check(mission, rows, environment)
    if worst(checked) == INFEASIBLE:
        return None, BEHIND
    if kinds is not None:
        wanted = {
            (g, KINDS[k]) for g, k in zip(GROUPS, kinds, strict=True) if k
        }
        truths = ideal(mission, rows, battery)
        if broken(truths) != wanted or any(
            t.met is None for t in truths.values()
        ):
            return None, FAIL
    tracks = Scenario(rows, battery, groups, fixed_parameters(environment))
    about = _describe(place, courses, w, checked, groups)
    return Planned(tracks, text, environment, about), ""


def pair(
    seed: int,
    period: str,
    kinds: Sequence[str | None] | None,
    zones: int,
    forms: Sequence[str],
) -> dict[str, Planned]:
    """Write the flights of a pair, which differ only in the form.

    Both have the same radii, weather, behaviour and forbidden areas, so a
    draw is kept only when it works in both forms.
    """
    refused: Counter[str] = Counter()
    for sky in range(1000):
        draw = Draw(derive(str(seed), f"weather/{sky}"))
        refused[WINDY] += weather(period, draw)[1]
        for behaviour in range(TRIES):
            found: dict[str, Planned] = {}
            for form in forms:
                planned, why = _attempt(
                    form, seed, period, kinds, zones, (sky, behaviour)
                )
                if planned is None:
                    refused[why] += 1
                    break
                found[form] = planned
            if len(found) == len(forms):
                counts = {k: v for k, v in refused.items() if v}
                return {
                    form: Planned(
                        *(p.tracks, p.mission, p.environment),
                        {**p.about, "refused_before": counts},
                    )
                    for form, p in found.items()
                }
    raise RuntimeError(f"no flight for seed {seed}, kinds {kinds}")
