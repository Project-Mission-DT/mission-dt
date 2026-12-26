"""Flights of X1: draws, moves, the 18 violations and the random block.

The planned tracks are judged as if the vehicles followed them exactly.
Each planned violation must happen, and nothing else may.
"""

from __future__ import annotations

import itertools
import math
import tomllib
from collections import Counter
from pathlib import Path

import pytest

from experiments.x1.draw import Draw, derive, master_seed
from experiments.x1.moves import Itinerary, Speeds, fixed
from experiments.x1.plan import (
    CALIBRATION,
    FULL,
    PLANNED,
    RANDOM,
    REHEARSAL,
    flights_of,
)
from experiments.x1.scenario import (
    DURATION_S,
    GROUPS,
    KINDS,
    VIOLATIONS,
    Scenario,
    scenario,
)
from mission_dt.mission import MissionSpec, load_mission
from mission_dt.mission.feasibility import CONTRADICTION, check_mission
from mission_dt.mission.judge import Truth, judge
from mission_dt.record.format import TrueState
from mission_dt.sitl.plan import TimedTrack, parse_routes

ROOT = Path(__file__).resolve().parents[2]
SEED = "0123456789abcdef0123456789abcdef"
STEP_S = 0.25


@pytest.fixture(scope="module")
def mission() -> MissionSpec:
    return load_mission(ROOT / "configs" / "missions" / "x1.toml")


def judged(flight: Scenario, mission: MissionSpec) -> dict[str, Truth]:
    """Judge a flight whose vehicles follow their tracks exactly."""
    truth = {}
    for name, track in parse_routes(
        tomllib.loads(flight.to_toml()), mission
    ).items():
        assert isinstance(track, TimedTrack)
        states = []
        for i in range(round((DURATION_S + 1.5) / STEP_S)):
            t = i * STEP_S
            goal = track.goal(t)
            signals = track.signals_at(t)
            state = TrueState(
                *(t, goal.lat, goal.lon, goal.altitude_m, 0.0),
                *(goal.east_mps, goal.north_mps, goal.up_mps),
                signals,
            )
            states.append(state)
        truth[name] = states
    return judge(mission, truth, 0.0, max_gap_s=2 * STEP_S)


def broken(truths: dict[str, Truth]) -> set[tuple[str, str]]:
    """Group and type of each objective that was violated."""
    found = set()
    for name, truth in truths.items():
        for violation in truth.violations:
            group = violation.vehicles[0].partition("-")[0]
            kind = name.removeprefix(f"{group}-")
            found.add((group, "path" if kind.endswith("path") else kind))
    return found


# ------------------------------------------------------------- draws
def test_seed_is_read_as_random_org_prints_it() -> None:
    spaced = " ".join(SEED[i : i + 2] for i in range(0, 32, 2)).upper()
    assert master_seed(spaced) == SEED
    for wrong in (SEED[:-1], SEED + "0", "g" * 32, ""):
        with pytest.raises(ValueError, match="32 hexadecimal digits"):
            master_seed(wrong)


def test_seeds_of_flights_are_fixed_by_the_master_seed() -> None:
    assert derive(SEED, "flight/p-001") == 2337750610911727813
    assert derive(SEED, "flight/p-001") != derive(SEED, "flight/p-002")


def test_draws_stay_in_their_ranges() -> None:
    draw = Draw(1)
    values = [draw.between(2.0, 3.0) for _ in range(1000)]
    assert 2.0 <= min(values) < 2.05
    assert 2.95 < max(values) < 3.0
    assert sorted(draw.shuffled(range(50))) == list(range(50))
    assert {draw.one_of("abc") for _ in range(100)} == set("abc")
    assert 350 < sum(draw.chance(0.4) for _ in range(1000)) < 450


# ------------------------------------------------------------- moves
def test_move_is_smooth_and_respects_the_speed() -> None:
    path = Itinerary(fixed((0.0, 0.0, 20.0)))
    end = path.go(fixed((80.0, 0.0, 20.0)), 10.0, Speeds(5.0))
    assert path.place(10.0) == (0.0, 0.0, 20.0)
    assert path.place(end) == pytest.approx((80.0, 0.0, 20.0))
    places = [path.place(10.0 + i * 0.01)[0] for i in range(3000)]
    fastest = max(b - a for a, b in itertools.pairwise(places))
    assert fastest / 0.01 == pytest.approx(5.0, rel=0.01)


def test_move_arrives_at_the_time_asked() -> None:
    path = Itinerary(lambda t: (0.0, t, 0.0))
    start = path.reach(fixed((0.0, 200.0, 0.0)), 100.0, Speeds(8.0))
    assert 0.0 < start < 100.0
    assert path.free_at == 100.0
    assert path.place(100.0)[1] == pytest.approx(200.0)
    with pytest.raises(ValueError, match="before the last one ends"):
        path.go(fixed((0.0, 0.0, 0.0)), 99.0, Speeds(8.0))


def test_busy_vehicle_arrives_later_and_not_faster() -> None:
    path = Itinerary(fixed((0.0, 0.0, 0.0)))
    path.go(fixed((0.0, 0.0, 0.0)), 95.0, Speeds(8.0))
    free = path.free_at
    aim, speeds = fixed((80.0, 0.0, 0.0)), Speeds(8.0)
    needed = path.seconds(aim, free, speeds)
    assert path.reach(aim, free + 2.0, speeds) == free
    assert path.free_at == pytest.approx(free + needed)
    assert needed > 10.0


@pytest.mark.parametrize("first", range(0, 18, 3))
def test_planned_quadcopters_can_fly_against_the_wind(first: int) -> None:
    kinds = tuple(KINDS)[first : first + 3]
    for seed in range(10):
        for name, rows in scenario(seed, kinds).rows.items():
            for a, b in itertools.pairwise(rows if "quad" in name else ()):
                speed = math.hypot(b[1] - a[1], b[2] - a[2]) / (b[0] - a[0])
                assert speed < 9.5, (seed, name, a[0])


def test_climb_takes_its_own_time() -> None:
    path = Itinerary(fixed((0.0, 0.0, 20.0)))
    up = path.seconds(fixed((0.0, 0.0, 60.0)), 0.0, Speeds(8.0))
    assert up == pytest.approx(1.5 * 40.0 / 1.8)


# ------------------------------------------------------------- flights
def test_mission_of_x1_has_no_contradiction(mission: MissionSpec) -> None:
    assert not [
        f for f in check_mission(mission) if f.severity == CONTRADICTION
    ]
    assert set(VIOLATIONS) == set(KINDS)
    assert len(KINDS) == 18


@pytest.mark.parametrize("seed", [11, 12, 13])
@pytest.mark.parametrize("first", range(0, 18, 3))
def test_each_planned_violation_happens_and_nothing_else(
    first: int, seed: int, mission: MissionSpec
) -> None:
    kinds = list(KINDS)[first : first + 3]
    flight = scenario(seed * 100 + first, kinds)
    planned = {
        (group, KINDS[kind]) for group, kind in zip(GROUPS, kinds, strict=True)
    }
    truths = judged(flight, mission)
    assert broken(truths) == planned
    assert not [t for t in truths.values() if t.met is None]


@pytest.mark.parametrize("seed", range(6))
def test_short_departures_are_no_violation(
    seed: int, mission: MissionSpec
) -> None:
    flight = scenario(seed, [None] * 3)
    assert all(about["short"] for about in flight.groups.values())
    assert all(t.met for t in judged(flight, mission).values())


def test_random_flights_differ_and_stay_flyable(mission: MissionSpec) -> None:
    flights = [scenario(seed, None) for seed in range(20)]
    assert len({f.to_toml() for f in flights}) == 20
    seen = Counter(
        kind for f in flights[:8] for _, kind in broken(judged(f, mission))
    )
    assert len(seen) >= 5  # most types of objective are broken by chance
    for flight in flights:
        for name, rows in flight.rows.items():
            assert all(z == 0 if "boat" in name else z >= 3 for *_, z in rows)
            for a, b in itertools.pairwise(rows):
                way = math.dist(a[1:3], b[1:3]) / (b[0] - a[0])
                assert way < (2.4 if "boat" in name else 12.0)


def test_flight_depends_only_on_its_seed() -> None:
    kinds = ["visit-late", None, "apart-slow"]
    assert scenario(5, kinds) == scenario(5, kinds)
    assert scenario(5, kinds) != scenario(6, kinds)


# ------------------------------------------------------------- the plan
def test_full_campaign_has_the_flights_that_were_decided() -> None:
    flights = flights_of(SEED, FULL)
    blocks = Counter(f.block for f in flights)
    assert blocks == {CALIBRATION: 100, PLANNED: 500, RANDOM: 500}
    assert len({f.id for f in flights}) == len({f.seed for f in flights})
    assert Counter(f.session for f in flights) == dict.fromkeys(
        range(1, 12), 100
    )
    assert {f.session for f in flights if f.block == CALIBRATION} == {1}
    for session in range(2, 12):
        here = [f.block for f in flights if f.session == session]
        assert here.count(PLANNED) == here.count(RANDOM) == 50
    planned = [f.kinds for f in flights if f.block == PLANNED]
    calm = sum(k == (None,) * 3 for k in planned)
    assert calm == 100
    kinds = Counter(k for f in planned if f for k in f if k)
    assert set(kinds.values()) == {66, 67}
    assert sum(kinds.values()) == 1200


def test_rehearsal_has_two_short_sessions() -> None:
    flights = flights_of("0" * 32, REHEARSAL)
    assert [f.session for f in flights] == [1] * 5 + [2] * 5
    assert {f.block for f in flights} == {CALIBRATION, PLANNED, RANDOM}
    assert flights_of(SEED, REHEARSAL) != flights
