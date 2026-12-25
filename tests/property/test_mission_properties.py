"""Properties of the mission declaration (mission_dt.mission, ADR 0008)."""

from __future__ import annotations

import math
import random

import pytest
from hypothesis import assume, given
from hypothesis import strategies as st

from mission_dt.mission.feasibility import distance_slack
from mission_dt.mission.geometry import Corridor, Region
from mission_dt.mission.objectives import TimeWindow
from mission_dt.mission.spec import Limits
from mission_dt.mission.weights import STEPS, weights_from_ranking

coordinates = st.floats(-300, 300, allow_nan=False)
points = st.tuples(coordinates, coordinates)
answers = st.lists(st.sampled_from(sorted(STEPS)), max_size=9)


@st.composite
def star_regions(draw: st.DrawFn) -> Region:
    """Polygons around the origin, most of them not convex."""
    n = draw(st.integers(3, 9))
    radii = draw(st.lists(st.floats(5, 200), min_size=n, max_size=n))
    return Region(
        "star",
        tuple(
            (
                r * math.cos(2 * math.pi * i / n),
                r * math.sin(2 * math.pi * i / n),
            )
            for i, r in enumerate(radii)
        ),
    )


@given(star_regions(), points, points)
def test_margin_changes_at_most_with_the_distance(
    region: Region, p: tuple[float, float], q: tuple[float, float]
) -> None:
    change = abs(region.margin(p) - region.margin(q))
    assert change <= math.dist(p, q) + 1e-6


@given(
    st.lists(points, min_size=2, max_size=6, unique=True),
    st.floats(1, 60),
    points,
    points,
)
def test_margin_of_a_corridor_changes_at_most_with_the_distance(
    path: list[tuple[float, float]],
    width: float,
    p: tuple[float, float],
    q: tuple[float, float],
) -> None:
    corridor = Corridor("c", tuple(path), width)
    change = abs(corridor.margin(p) - corridor.margin(q))
    assert change <= math.dist(p, q) + 1e-6
    assert corridor.margin(p) <= width / 2
    for point in path:
        assert corridor.margin(point) == pytest.approx(width / 2)


@given(star_regions(), points)
def test_no_point_beats_the_widest_one(
    region: Region, p: tuple[float, float]
) -> None:
    best, margin = region.widest_point
    assert margin > 0
    assert region.margin(best) == margin
    assert region.margin(p) <= margin + 0.4 + 1e-6  # 0.1% of 400 m


@given(answers)
def test_weights_add_up_and_follow_the_ranking(importance: list[str]) -> None:
    weights = weights_from_ranking(importance)
    assert sum(weights) == pytest.approx(1)
    for answer, a, b in zip(importance, weights, weights[1:], strict=False):
        if answer == "equal":
            assert a == b
        else:
            assert a > b
    assert weights[-1] > 0


intervals = st.lists(
    st.tuples(st.integers(0, 50), st.integers(1, 20)).map(
        lambda t: (float(t[0]), float(t[0] + t[1]))
    ),
    min_size=1,
    max_size=5,
)


@given(intervals, intervals, st.floats(0, 70))
def test_taking_a_window_out(
    kept: list[tuple[float, float]],
    taken: list[tuple[float, float]],
    t: float,
) -> None:
    window, other = TimeWindow.of(kept), TimeWindow.of(taken)
    rest = window.without(other)
    borders = {x for pair in other.intervals for x in pair}
    assume(t not in borders)
    expected = window.contains(t) and not other.contains(t)
    assert (rest is not None and rest.contains(t)) is expected


limits = st.builds(
    Limits,
    position_error_m=st.floats(0, 5),
    speed_mps=st.floats(0, 15),
    drift_mps=st.floats(0, 5),
    altitude_error_m=st.floats(0, 5),
    vertical_rate_mps=st.floats(0, 3),
    clock_error_s=st.floats(0, 0.5),
)


def _vector(
    rng: random.Random, horizontal: float, vertical: float
) -> tuple[float, float, float]:
    """Random vector inside a cylinder, often at its border."""
    angle = rng.uniform(0, 2 * math.pi)
    r = horizontal * rng.choice((1.0, rng.random()))
    z = vertical * rng.choice((-1.0, 1.0, rng.uniform(-1, 1)))
    return (r * math.cos(angle), r * math.sin(angle), z)


@given(limits, limits, st.floats(0, 3), st.floats(0, 1), st.integers(0, 10**6))
def test_slack_guarantees_a_sure_distance(
    a: Limits, b: Limits, age: float, apart: float, seed: int
) -> None:
    """With the slack at the reports, the smallest distance is above d.

    Two vehicles in straight lines report with any allowed error; the
    distance between the centers, less the radii of the sets, must stay
    above the limit whenever the true margin was at least the slack.
    """
    rng = random.Random(seed)
    slack = distance_slack(a, b, age, apart)
    minimum = 20.0
    # Instants of the two measurements and of the verdict (at zero).
    t_a = rng.uniform(-age, age)
    t_b = min(age, max(-age, t_a + rng.uniform(-apart, apart)))
    v_a = _vector(rng, a.horizontal_rate_mps, a.vertical_rate_mps)
    v_b = _vector(rng, b.horizontal_rate_mps, b.vertical_rate_mps)
    start = rng.uniform(minimum + slack, minimum + slack + 150)
    angle = rng.uniform(0, 2 * math.pi)
    p_b = (start * math.cos(angle), start * math.sin(angle), 0.0)

    def at(
        p: tuple[float, float, float],
        v: tuple[float, float, float],
        t: float,
    ) -> tuple[float, float, float]:
        return (p[0] + v[0] * t, p[1] + v[1] * t, p[2] + v[2] * t)

    origin = (0.0, 0.0, 0.0)
    # The clock error puts the values at another instant than the report.
    true_a = t_a + rng.uniform(-a.clock_error_s, a.clock_error_s)
    true_b = t_b + rng.uniform(-b.clock_error_s, b.clock_error_s)
    assume(abs(true_a - true_b) <= apart)
    for t in (0.0, true_a, true_b):
        gap = math.dist(at(origin, v_a, t), at(p_b, v_b, t))
        assume(gap >= minimum + slack)
    error_a = _vector(rng, a.position_error_m, a.altitude_error_m)
    error_b = _vector(rng, b.position_error_m, b.altitude_error_m)
    reported_a = at(at(origin, v_a, true_a), error_a, 1)
    reported_b = at(at(p_b, v_b, true_b), error_b, 1)
    smallest = (
        math.dist(reported_a, reported_b)
        - a.cylinder_radius(abs(t_a))
        - b.cylinder_radius(abs(t_b))
    )
    assert smallest >= minimum - 1e-6
