"""The plan of X1b, its places and its weather."""

from __future__ import annotations

import itertools
import math
from collections import Counter

import pytest

from experiments.x1.draw import Draw
from experiments.x1b.plan import (
    BRIDGE,
    CALIBRATION,
    LIMIT,
    PLANNED,
    RANDOM,
    flights_of,
    rehearsal_of,
)
from experiments.x1b.scenario import KINDS, ZONE_KINDS
from experiments.x1b.shape import (
    CIRCULAR,
    FORMS,
    IRREGULAR,
    IRREGULAR_BANDS_M,
    shape,
)
from experiments.x1b.weather import (
    GUST_LIMIT_MPS,
    OVER_WATER,
    PERIODS,
    hours,
    weather,
)

SEED = "0123456789abcdef0123456789abcdef"


def test_campaign_has_the_flights_that_were_decided() -> None:
    flights = flights_of(SEED)
    assert Counter(f.block for f in flights) == {
        CALIBRATION: 100,
        PLANNED: 240,
        RANDOM: 240,
        BRIDGE: 80,
        LIMIT: 40,
    }
    assert len({f.id for f in flights}) == 700
    main = [f for f in flights if f.block in (PLANNED, RANDOM)]
    cells = Counter((f.form, f.period, f.zones > 0, f.block) for f in main)
    assert len(cells) == 24
    assert set(cells.values()) == {20}


def test_sessions_are_small_and_calibration_comes_first() -> None:
    flights = flights_of(SEED)
    sizes = Counter(f.session for f in flights)
    assert len(sizes) == 14
    assert max(sizes.values()) <= 51
    assert {f.session for f in flights if f.block == CALIBRATION} == {1, 2}
    assert [f.session for f in flights] == sorted(f.session for f in flights)


def test_flights_of_a_pair_differ_only_in_the_form() -> None:
    pairs: dict[str, list[object]] = {}
    for f in flights_of(SEED):
        if f.block != BRIDGE:
            same = (f.session, f.period, f.zones, f.kinds, f.seed, f.target)
            pairs.setdefault(f.pair, []).append((f.form, same))
    assert len(pairs) == 310
    for first, second in pairs.values():
        assert (first[0], second[0]) == FORMS  # type: ignore[index]
        assert first[1] == second[1]  # type: ignore[index]


def test_kinds_are_shared_equally() -> None:
    main = [f for f in flights_of(SEED) if f.block == PLANNED]
    count = Counter(k for f in main for k in f.kinds or ())
    assert count.pop(None) == 144
    assert set(count) == set(KINDS)
    assert len(KINDS) == 20
    assert set(count.values()) <= {28, 30}
    for f in main:
        of_zones = sum(k in ZONE_KINDS for k in f.kinds or ())
        assert of_zones <= min(1, f.zones)


def test_plan_depends_only_on_the_master_seed() -> None:
    assert flights_of(SEED) == flights_of(SEED)
    assert flights_of(SEED) != flights_of(SEED[::-1])


def test_rehearsal_shows_every_block_in_two_sessions() -> None:
    flights = rehearsal_of("0" * 32)
    assert [f.session for f in flights] == [1] * 5 + [2] * 5
    assert len({f.id for f in flights}) == 10
    assert {f.block for f in flights} == {
        *(CALIBRATION, PLANNED, RANDOM, BRIDGE, LIMIT)
    }


# ------------------------------------------------------------- places
@pytest.mark.parametrize("seed", range(40))
def test_places_have_room_everywhere(seed: int) -> None:
    round_, wavy = shape(CIRCULAR, seed), shape(IRREGULAR, seed)
    for a, b in zip(
        (round_.land, round_.water, round_.island),
        (wavy.land, wavy.water, wavy.island),
        strict=True,
    ):
        assert a.radius_m == b.radius_m
        assert not a.waves
    assert 300 <= round_.land.radius_m <= 400
    assert 140 <= round_.water.radius_m <= 200
    assert 35 <= round_.island.radius_m <= 60
    water, land = wavy.bands()
    assert water >= IRREGULAR_BANDS_M[0]
    assert land >= IRREGULAR_BANDS_M[1]


def test_description_measures_the_place() -> None:
    place = shape(CIRCULAR, 3)
    about = place.describe()["land"]
    assert isinstance(about, dict)
    circle = math.pi * place.land.radius_m**2
    assert about["inside_m2"] == pytest.approx(circle, rel=0.01)


# ------------------------------------------------------------ weather
def test_wind_table_has_every_hour_of_the_records() -> None:
    assert sum(n for p in PERIODS for *_, n in hours(p)) == 27961
    assert all(g >= m for p in PERIODS for m, g, _ in hours(p))


@pytest.mark.parametrize("period", PERIODS)
def test_weather_stays_below_the_limit(period: str) -> None:
    draw = Draw(7)
    for _ in range(100):
        w, _ = weather(period, draw)
        assert w.gust_mps <= GUST_LIMIT_MPS
        assert max(g.peak_mps for g in w.gusts) == w.gust_mps
        ends = [g.start_s + g.rise_s + g.hold_s + g.fall_s for g in w.gusts]
        starts = [g.start_s for g in w.gusts]
        for end, start in itertools.pairwise(
            x for pair in zip(starts, ends, strict=True) for x in pair
        ):
            assert end < start
        means = w.means(OVER_WATER[period])
        assert means["water"] >= means["land"]
