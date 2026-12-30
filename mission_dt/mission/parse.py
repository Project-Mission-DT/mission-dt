"""Read and check a mission declaration in TOML (ADR 0008).

``doc/mission-declaration.md`` describes every field. A file with an
unknown field, a missing one or a reference to something undeclared is
refused, with the place of the problem in the message.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import tomllib
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .geometry import Corridor, LocalFrame, Place, Point, Region
from .objectives import (
    ALTITUDE,
    AllOf,
    Always,
    And,
    Apart,
    AtLeast,
    AtMost,
    Condition,
    CountAtLeast,
    Eventually,
    Inside,
    Near,
    Not,
    ReachedBefore,
    Respond,
    Timed,
    TimeWindow,
)
from .spec import (
    GROUP,
    MISSION,
    SCOPES,
    VEHICLE,
    Group,
    Level,
    Limits,
    MissionSpec,
    Objective,
    SignalLimits,
    Vehicle,
)
from .weights import SLIGHTLY, weights_from_numbers, weights_from_ranking

SCHEMA = 1
AERIAL = "aerial"
SURFACE = "surface"
DOMAINS = (AERIAL, SURFACE)
PAIRS_ALL = "all"
PAIRS_LEADER = "leader"

STAY_INSIDE = "stay_inside"
STAY_OUTSIDE = "stay_outside"
KEEP_APART = "keep_apart"
STAY_CLOSE = "stay_close"
FORMATION = "formation"
KEEP_BETWEEN = "keep_between"
REACH = "reach"
RESPOND = "respond"


class MissionError(ValueError):
    """Raised when a mission declaration is invalid."""


class _Table:
    """A TOML table that knows its place and which fields were read."""

    def __init__(self, data: Any, where: str) -> None:
        if not isinstance(data, Mapping):
            raise MissionError(f"{where} must be a table")
        self._data = data
        self.where = where
        self._prefix = f"{where}." if where else ""
        self._read: set[str] = set()

    def __contains__(self, key: str) -> bool:
        return key in self._data

    def fail(self, key: str, problem: str) -> MissionError:
        """Error about one field."""
        return MissionError(f"{self._prefix}{key} {problem}")

    def raw(self, key: str) -> Any:
        """Value of a required field."""
        self._read.add(key)
        if key not in self._data:
            raise MissionError(f"missing field {self._prefix}{key}")
        return self._data[key]

    def text(self, key: str, default: str | None = None) -> str:
        """Return a field that holds non-empty text."""
        if default is not None and key not in self._data:
            return default
        value = self.raw(key)
        if not isinstance(value, str) or not value.strip():
            raise self.fail(key, "must be non-empty text")
        return value

    def choice(
        self, key: str, options: Sequence[str], default: str | None = None
    ) -> str:
        """Return a text field with a fixed set of values."""
        value = self.text(key, default)
        if value not in options:
            raise self.fail(key, f"must be one of {', '.join(options)}")
        return value

    def number(
        self,
        key: str,
        default: float | None = None,
        minimum: float | None = 0.0,
        above: float | None = None,
    ) -> float:
        """Return a finite number, not negative unless told otherwise."""
        if default is not None and key not in self._data:
            return default
        value = _number(self.raw(key), f"{self._prefix}{key}")
        if above is not None and value <= above:
            raise self.fail(key, f"must be above {above:g}")
        if minimum is not None and value < minimum:
            raise self.fail(key, f"must be at least {minimum:g}")
        return value

    def optional_number(
        self, key: str, minimum: float | None = 0.0
    ) -> float | None:
        """Return a number, or None when the field is absent."""
        if key not in self._data:
            return None
        return self.number(key, minimum=minimum)

    def items(self, key: str) -> list[Any]:
        """Return a list that is not empty."""
        value = self.raw(key)
        if not isinstance(value, list) or not value:
            raise self.fail(key, "must be a list that is not empty")
        return value

    def names(self, key: str) -> list[str]:
        """Return a list of distinct, non-empty texts."""
        values = self.items(key)
        if any(not isinstance(v, str) or not v.strip() for v in values):
            raise self.fail(key, "must hold only non-empty text")
        repeated = sorted({v for v in values if values.count(v) > 1})
        if repeated:
            raise self.fail(key, f"repeats {', '.join(repeated)}")
        return values

    def points(self, key: str) -> list[Point]:
        """Return a list of pairs of numbers."""
        return [
            _pair(item, f"{self._prefix}{key}[{i}]")
            for i, item in enumerate(self.items(key), start=1)
        ]

    def tables(self, key: str) -> list[_Table]:
        """List of tables (``[[key]]``), each with its place."""
        return [
            _Table(item, f"{self._prefix}{key}[{i}]")
            for i, item in enumerate(self.items(key), start=1)
        ]

    def named_tables(self, key: str) -> dict[str, _Table]:
        """Tables with a name (``[key.name]``); empty when absent."""
        if key not in self._data:
            return {}
        value = self.raw(key)
        if not isinstance(value, Mapping):
            raise self.fail(key, "must hold named tables")
        return {
            name: _Table(item, f"{self._prefix}{key}.{name}")
            for name, item in value.items()
        }

    def done(self) -> None:
        """Refuse fields that nobody read."""
        unknown = sorted(set(self._data) - self._read)
        if unknown:
            place = f"{self.where}: " if self.where else ""
            raise MissionError(f"{place}unknown field {', '.join(unknown)}")


def _number(value: Any, where: str) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise MissionError(f"{where} must be a number")
    if not math.isfinite(value):
        raise MissionError(f"{where} must be finite")
    return float(value)


def _pair(value: Any, where: str) -> Point:
    if not isinstance(value, list) or len(value) != 2:
        raise MissionError(f"{where} must be a pair of numbers")
    return (_number(value[0], where), _number(value[1], where))


def load_mission(path: str | Path) -> MissionSpec:
    """Read a mission declaration from a TOML file."""
    path = Path(path)
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        raise MissionError(f"cannot read {path}: {exc}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise MissionError(f"{path} is not valid TOML: {exc}") from exc
    return parse_mission(data)


def parse_mission(data: Mapping[str, Any]) -> MissionSpec:
    """Build a mission from the content of its file."""
    top = _Table(data, "")
    if top.raw("schema") != SCHEMA:
        raise MissionError(f"schema must be {SCHEMA}")
    head = _Table(top.raw("mission"), "mission")
    mission_id = head.text("id")
    description = head.text("description", "")
    duration = head.number("duration_s", above=0.0)
    lat, lon = _pair(head.raw("origin_deg"), "mission.origin_deg")
    if not (-85 <= lat <= 85 and -180 <= lon <= 180):
        raise head.fail("origin_deg", "must be latitude and longitude")
    period = head.number("telemetry_period_s", above=0.0)
    head.done()
    frame = LocalFrame(lat, lon)
    vehicles = _vehicles(top)
    groups = _groups(top, vehicles)
    regions = {
        name: _region(name, table, frame)
        for name, table in top.named_tables("regions").items()
    }
    levels, places = _levels(top)
    builder = _ObjectiveBuilder(duration, vehicles, groups, regions)
    objectives = {}
    declared = top.named_tables("objectives")
    missing = [name for name in places if name not in declared]
    if missing:
        raise MissionError(f"levels rank undeclared: {', '.join(missing)}")
    for name, table in declared.items():
        if name not in places:
            raise MissionError(f"objectives.{name} is not in any level")
        objectives[name] = builder.build(name, table, places[name])
    top.done()
    return MissionSpec(
        id=mission_id,
        description=description,
        duration_s=duration,
        frame=frame,
        telemetry_period_s=period,
        vehicles=vehicles,
        groups=groups,
        regions=regions,
        levels=levels,
        objectives=objectives,
        digest=content_digest(data),
    )


def content_digest(data: Mapping[str, Any]) -> str:
    """Return a short SHA-256 of the content, without comments or layout."""

    def plain(value: Any) -> Any:
        if isinstance(value, Mapping):
            return {k: plain(v) for k, v in value.items()}
        if isinstance(value, list):
            return [plain(v) for v in value]
        if isinstance(value, float) and value.is_integer():
            return int(value)
        return value

    text = json.dumps(plain(data), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


# ----------------------------------------------------------------------
# Vehicles, groups and regions
# ----------------------------------------------------------------------
def _vehicles(top: _Table) -> dict[str, Vehicle]:
    classes = {
        name: _vehicle_class(table)
        for name, table in top.named_tables("vehicle_classes").items()
    }
    vehicles: dict[str, Vehicle] = {}
    for table in top.tables("vehicles"):
        name = table.text("id")
        class_name = table.text("class")
        table.done()
        if name in vehicles:
            raise MissionError(f"vehicles repeats {name}")
        if class_name not in classes:
            raise MissionError(
                f"vehicle {name}: undeclared class {class_name}"
            )
        domain, limits = classes[class_name]
        vehicles[name] = Vehicle(name, class_name, domain, limits)
    return vehicles


def _vehicle_class(table: _Table) -> tuple[str, Limits]:
    domain = table.choice("domain", DOMAINS)
    # A boat stays at the surface: its altitude is zero unless declared.
    default = 0.0 if domain == SURFACE else None
    velocity_error = table.optional_number("velocity_error_mps")
    acceleration = table.optional_number("acceleration_mps2")
    if (velocity_error is None) != (acceleration is None):
        raise MissionError(
            f"{table.where}: velocity_error_mps and acceleration_mps2 "
            "must be declared together"
        )
    signals = {}
    for name, signal in table.named_tables("signals").items():
        if name == ALTITUDE:
            raise MissionError(f"{signal.where}: altitude is not a signal")
        signals[name] = SignalLimits(
            signal.number("error"), signal.number("rate_per_s")
        )
        signal.done()
    limits = Limits(
        position_error_m=table.number("position_error_m"),
        speed_mps=table.number("speed_mps"),
        drift_mps=table.number("drift_mps"),
        altitude_error_m=table.number("altitude_error_m", default),
        vertical_rate_mps=table.number("vertical_rate_mps", default),
        velocity_error_mps=velocity_error,
        acceleration_mps2=acceleration,
        clock_error_s=table.number("clock_error_s", 0.0),
        signals=signals,
    )
    table.done()
    return domain, limits


def _groups(top: _Table, vehicles: Mapping[str, Vehicle]) -> dict[str, Group]:
    groups: dict[str, Group] = {}
    owner: dict[str, str] = {}
    for name, table in top.named_tables("groups").items():
        members = table.names("vehicles")
        for member in members:
            if member not in vehicles:
                raise table.fail("vehicles", f"names undeclared {member}")
            if member in owner:
                raise MissionError(
                    f"vehicle {member} is in groups {owner[member]} and {name}"
                )
            owner[member] = name
        leader = table.text("leader") if "leader" in table else None
        if leader is not None and leader not in members:
            raise table.fail("leader", "must be a vehicle of the group")
        table.done()
        groups[name] = Group(name, tuple(members), leader)
    return groups


def _region(name: str, table: _Table, frame: LocalFrame) -> Place:
    shapes = ("vertices_m", "vertices_deg", "path_m", "path_deg")
    given = [key for key in shapes if key in table]
    if len(given) != 1:
        raise MissionError(f"{table.where} needs one of {', '.join(shapes)}")
    key = given[0]
    points = table.points(key)
    if key.endswith("_deg"):
        points = [frame.to_local(*p) for p in points]
    width = None
    if key.startswith("path"):
        width = table.number("width_m", above=0.0)
    table.done()
    try:
        if width is not None:
            return Corridor(name, tuple(points), width)
        return Region(name, tuple(points))
    except ValueError as exc:
        raise MissionError(str(exc)) from exc


# ----------------------------------------------------------------------
# Priorities
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class _Place:
    """Level, rank and weight of one objective."""

    level: int
    rank: int
    weight: float
    tied: bool


def _levels(top: _Table) -> tuple[tuple[Level, ...], dict[str, _Place]]:
    levels = []
    places: dict[str, _Place] = {}
    for number, table in enumerate(top.tables("levels"), start=1):
        name = table.text("name")
        ranking = table.names("ranking")
        weights, ties = _level_weights(table, len(ranking))
        table.done()
        for i, objective in enumerate(ranking):
            if objective in places:
                raise MissionError(f"{objective} is ranked in two levels")
            places[objective] = _Place(number, i + 1, weights[i], ties[i])
        levels.append(Level(number, name, tuple(ranking)))
    return tuple(levels), places


def _level_weights(
    table: _Table, count: int
) -> tuple[tuple[float, ...], list[bool]]:
    if "importance" in table and "weights" in table:
        raise MissionError(
            f"{table.where} takes importance or weights, not both"
        )
    try:
        if "weights" in table:
            numbers = [
                _number(v, f"{table.where}.weights")
                for v in table.items("weights")
            ]
            if len(numbers) != count:
                raise table.fail("weights", f"must hold {count} numbers")
            weights = weights_from_numbers(numbers)
            ties = [a == b for a, b in itertools.pairwise(numbers)]
            return weights, [*ties, False]
        answers: list[Any] = [SLIGHTLY] * (count - 1)
        if "importance" in table:
            answers = table.raw("importance")
            if not isinstance(answers, list) or len(answers) != count - 1:
                raise table.fail(
                    "importance", f"must hold {count - 1} answers"
                )
        weights = weights_from_ranking(answers)
    except MissionError:
        raise
    except ValueError as exc:
        raise MissionError(f"{table.where}: {exc}") from exc
    return weights, [*(a == "equal" for a in answers), False]


# ----------------------------------------------------------------------
# Objectives
# ----------------------------------------------------------------------
class _ObjectiveBuilder:
    """Turns the table of an objective into a timed formula."""

    def __init__(
        self,
        duration_s: float,
        vehicles: Mapping[str, Vehicle],
        groups: Mapping[str, Group],
        regions: Mapping[str, Place],
    ) -> None:
        self.duration_s = duration_s
        self.vehicles = vehicles
        self.groups = groups
        self.regions = regions
        self.kinds: dict[
            str, Callable[[_Table, tuple[str, ...], Group | None], Timed]
        ] = {
            STAY_INSIDE: self._stay_inside,
            STAY_OUTSIDE: self._stay_outside,
            KEEP_APART: self._keep_apart,
            STAY_CLOSE: self._stay_close,
            FORMATION: self._formation,
            KEEP_BETWEEN: self._keep_between,
            REACH: self._reach,
            RESPOND: self._respond,
        }

    def build(self, name: str, table: _Table, place: _Place) -> Objective:
        """Build one objective from its table and its place."""
        kind = table.choice("type", tuple(self.kinds))
        scope = table.choice("scope", SCOPES)
        target, members, group = self._members(table, scope)
        formula = self.kinds[kind](table, members, group)
        description = table.text("description", "")
        table.done()
        return Objective(
            id=name,
            kind=kind,
            scope=scope,
            target=target,
            formula=formula,
            level=place.level,
            rank=place.rank,
            weight=place.weight,
            tied_with_next=place.tied,
            description=description,
        )

    def _members(
        self, table: _Table, scope: str
    ) -> tuple[str, tuple[str, ...], Group | None]:
        group = None
        if scope == VEHICLE:
            target = table.text("vehicle")
            if target not in self.vehicles:
                raise table.fail("vehicle", f"names undeclared {target}")
            return target, (target,), None
        if scope == GROUP:
            target = table.text("group")
            if target not in self.groups:
                raise table.fail("group", f"names undeclared {target}")
            group = self.groups[target]
            members = group.vehicles
        else:
            target, members = MISSION, tuple(self.vehicles)
        if "domain" in table:
            domain = table.choice("domain", DOMAINS)
            members = tuple(
                m for m in members if self.vehicles[m].domain == domain
            )
            if not members:
                raise table.fail("domain", f"has no vehicle in {target}")
        return target, members, group

    # ---------------------------------------------------- shared fields
    def _window(self, table: _Table) -> TimeWindow:
        if "windows_s" not in table:
            return TimeWindow(((0.0, self.duration_s),))
        return self._intervals(table, "windows_s")

    def _intervals(self, table: _Table, key: str) -> TimeWindow:
        intervals = table.points(key)
        for start, end in intervals:
            if not 0 <= start < end <= self.duration_s:
                raise table.fail(
                    key,
                    "must hold [start, end] pairs inside the mission, "
                    f"0 to {self.duration_s:g} s",
                )
        return TimeWindow.of(intervals)

    def _region_of(self, table: _Table, key: str = "region") -> Place:
        name = table.text(key)
        if name not in self.regions:
            raise table.fail(key, f"names undeclared {name}")
        return self.regions[name]

    def _lasting(
        self,
        table: _Table,
        window: TimeWindow,
        parts: Iterable[Condition],
    ) -> Timed:
        """Every part holds all the time, or is back within a tolerance.

        With ``tolerance_s``, whenever a part does not hold it must hold
        again within that time. Each part has a tolerance of its own.
        """
        if "tolerance_s" not in table:
            return Always(window, _all(parts))
        within = table.number("tolerance_s", above=0.0)
        return _each(Respond(window, Not(p), p, within) for p in parts)

    def _count(self, table: _Table, members: tuple[str, ...]) -> int | None:
        if "at_least" not in table:
            return None
        value = table.raw("at_least")
        if isinstance(value, bool) or not isinstance(value, int):
            raise table.fail("at_least", "must be a whole number")
        if not 1 <= value <= len(members):
            raise table.fail("at_least", f"must be 1 to {len(members)}")
        return value

    def _pairs(
        self, table: _Table, members: tuple[str, ...], group: Group | None
    ) -> list[tuple[str, str]]:
        if len(members) < 2:
            raise MissionError(f"{table.where} needs two or more vehicles")
        mode = table.choice("pairs", (PAIRS_ALL, PAIRS_LEADER), PAIRS_ALL)
        if mode == PAIRS_ALL:
            return list(itertools.combinations(members, 2))
        if group is None or group.leader is None:
            raise table.fail("pairs", "needs a group with a leader")
        leader = group.leader
        return [(leader, m) for m in members if m != leader]

    def _quantity(self, table: _Table, members: tuple[str, ...]) -> str:
        name = table.text("quantity")
        for member in members:
            signals = self.vehicles[member].limits.signals
            if name != ALTITUDE and name not in signals:
                raise table.fail(
                    "quantity", f"{name} is not declared for {member}"
                )
        return name

    # ------------------------------------------------------------ types
    def _stay_inside(
        self, table: _Table, members: tuple[str, ...], group: Group | None
    ) -> Timed:
        region = self._region_of(table)
        count = self._count(table, members)
        parts: list[Condition] = [Inside(m, region) for m in members]
        if count is not None:
            parts = [_inside(members, region, count)]
        return self._lasting(table, self._window(table), parts)

    def _stay_outside(
        self, table: _Table, members: tuple[str, ...], group: Group | None
    ) -> Timed:
        region = self._region_of(table)
        parts = [Not(Inside(m, region)) for m in members]
        return self._lasting(table, self._window(table), parts)

    def _keep_apart(
        self, table: _Table, members: tuple[str, ...], group: Group | None
    ) -> Timed:
        distance = table.number("distance_m", above=0.0)
        pairs = self._pairs(table, members, group)
        return Always(
            self._window(table),
            _all(Apart(a, b, distance) for a, b in pairs),
        )

    def _stay_close(
        self, table: _Table, members: tuple[str, ...], group: Group | None
    ) -> Timed:
        distance = table.number("distance_m", above=0.0)
        pairs = self._pairs(table, members, group)
        return self._lasting(
            table,
            self._window(table),
            [Near(a, b, distance) for a, b in pairs],
        )

    def _formation(
        self, table: _Table, members: tuple[str, ...], group: Group | None
    ) -> Timed:
        nearest = table.number("min_distance_m")
        farthest = table.number("max_distance_m", above=0.0)
        if nearest >= farthest:
            raise table.fail("min_distance_m", "must be below the maximum")
        window: TimeWindow | None = self._window(table)
        if "maneuvers_s" in table:
            declared = self._intervals(table, "maneuvers_s")
            window = self._window(table).without(declared)
        if window is None:
            raise table.fail("maneuvers_s", "leaves no time in formation")
        bands = [
            And((Apart(a, b, nearest), Near(a, b, farthest)))
            for a, b in self._pairs(table, members, group)
        ]
        return self._lasting(table, window, bands)

    def _keep_between(
        self, table: _Table, members: tuple[str, ...], group: Group | None
    ) -> Timed:
        quantity = self._quantity(table, members)
        low = table.optional_number("min", minimum=None)
        high = table.optional_number("max", minimum=None)
        if low is None and high is None:
            raise MissionError(f"{table.where} needs min, max or both")
        if low is not None and high is not None and low >= high:
            raise table.fail("min", "must be below max")
        limits: list[Condition] = []
        for member in members:
            if low is not None:
                limits.append(AtLeast(member, quantity, low))
            if high is not None:
                limits.append(AtMost(member, quantity, high))
        return Always(self._window(table), _all(limits))

    def _reach(
        self, table: _Table, members: tuple[str, ...], group: Group | None
    ) -> Timed:
        region = self._region_of(table)
        if "deadline_s" in table and "windows_s" in table:
            raise MissionError(
                f"{table.where} takes deadline_s or windows_s, not both"
            )
        window = self._window(table)
        if "deadline_s" in table:
            deadline = table.number("deadline_s", above=0.0)
            if deadline > self.duration_s:
                raise table.fail("deadline_s", "is after the mission ends")
            window = TimeWindow(((0.0, deadline),))
        early: list[Timed] = []
        if "not_before_s" in table:
            if "windows_s" in table:
                raise MissionError(
                    f"{table.where} takes not_before_s or windows_s, not both"
                )
            start = table.number("not_before_s", above=0.0)
            if start >= window.end:
                raise table.fail(
                    "not_before_s", f"must be below {window.end:g}"
                )
            away = _all(Not(Inside(m, region)) for m in members)
            early = [Always(TimeWindow(((0.0, start),)), away)]
            window = TimeWindow(((start, window.end),))
        together = False
        if "together" in table:
            together = table.raw("together")
            if not isinstance(together, bool):
                raise table.fail("together", "must be true or false")
        count = self._count(table, members)
        if together or count is not None:
            return _each(
                [*early, Eventually(window, _inside(members, region, count))]
            )
        return _each(
            [*early, *(Eventually(window, Inside(m, region)) for m in members)]
        )

    def _respond(
        self, table: _Table, members: tuple[str, ...], group: Group | None
    ) -> Timed:
        region = self._region_of(table)
        within = table.number("within_s", above=0.0)
        quantity = self._quantity(table, members)
        if ("below" in table) == ("above" in table):
            raise MissionError(f"{table.where} needs below or above, not both")
        window = self._window(table)
        kind = AtMost if "below" in table else AtLeast
        bound = table.number(
            "below" if "below" in table else "above", minimum=None
        )
        rules = self._rules(table, within)
        answers: list[Timed] = []
        for m in members:
            event = kind(m, quantity, bound)
            # The first rule whose place was reached decides; the region of
            # the objective itself is the default.
            passed: list[Condition] = []
            for after, place, limit in rules:
                reached = ReachedBefore(m, after, event)
                trigger = _all([event, *passed, reached])
                answers.append(
                    Respond(window, trigger, Inside(m, place), limit)
                )
                passed.append(Not(reached))
            answers.append(
                Respond(
                    window,
                    _all([event, *passed]),
                    Inside(m, region),
                    within,
                )
            )
        return _each(answers)

    def _rules(
        self, table: _Table, within_s: float
    ) -> list[tuple[Place, Place, float]]:
        if "rules" not in table:
            return []
        rules = []
        places: set[str] = set()
        for rule in table.tables("rules"):
            after = self._region_of(rule, "after")
            if after.name in places:
                raise rule.fail("after", f"repeats {after.name}")
            places.add(after.name)
            place = self._region_of(rule)
            limit = rule.number("within_s", within_s, above=0.0)
            rule.done()
            rules.append((after, place, limit))
        return rules


def _all(parts: Iterable[Condition]) -> Condition:
    items = tuple(parts)
    return items[0] if len(items) == 1 else And(items)


def _each(parts: Iterable[Timed]) -> Timed:
    items = tuple(parts)
    return items[0] if len(items) == 1 else AllOf(items)


def _inside(
    members: tuple[str, ...], region: Place, count: int | None
) -> Condition:
    parts = tuple(Inside(m, region) for m in members)
    if count is None or count == len(parts):
        return _all(parts)
    return CountAtLeast(count, parts)
