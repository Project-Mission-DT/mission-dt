"""Regions and the local frame (mission_dt.mission.geometry, ADR 0008)."""

from __future__ import annotations

import math

import pytest

from mission_dt.agents import BASE_LAT, BASE_LON
from mission_dt.mission.geometry import (
    Corridor,
    LocalFrame,
    Region,
    polygon_problem,
)
from mission_dt.model import State, horiz_dist

SQUARE = Region("square", ((0, 0), (10, 0), (10, 10), (0, 10)))
# An L: the corner at (10, 10) points inwards.
BEND = Region("bend", ((0, 0), (20, 0), (20, 10), (10, 10), (10, 20), (0, 20)))


@pytest.mark.parametrize(
    ("point", "margin"),
    [
        ((5, 5), 5),
        ((1, 5), 1),
        ((0, 5), 0),
        ((10, 10), 0),
        ((-3, 5), -3),
        ((13, 14), -5),  # nearest point is the corner
    ],
)
def test_margin_of_a_square(point: tuple[float, float], margin: float) -> None:
    assert SQUARE.margin(point) == pytest.approx(margin)


def test_margin_near_an_inward_corner() -> None:
    assert BEND.margin((15, 15)) == pytest.approx(-5)
    assert BEND.margin((7, 6)) == pytest.approx(5)
    assert BEND.margin((5, 15)) == pytest.approx(5)


def test_direction_of_the_vertices_does_not_matter() -> None:
    turned = Region("turned", BEND.vertices[::-1])
    for point in ((5, 5), (15, 15), (15, 5), (-1, -1)):
        assert turned.margin(point) == pytest.approx(BEND.margin(point))


def test_widest_point_of_a_square_and_of_a_bend() -> None:
    center, margin = SQUARE.widest_point
    assert margin == pytest.approx(5, abs=0.02)
    assert center == pytest.approx((5, 5), abs=0.05)
    # Largest circle of the L: touches both outer walls and the corner.
    best = 20 - 10 * math.sqrt(2)
    point, margin = BEND.widest_point
    assert best - 0.02 <= margin <= best + 1e-9
    assert BEND.margin(point) == margin


@pytest.mark.parametrize(
    ("vertices", "problem"),
    [
        ([(0, 0), (1, 0)], "at least 3"),
        ([(0, 0), (0, 0), (1, 1)], "vertex 1 is repeated"),
        ([(0, 0), (1, 1), (0, 0)], "vertex 3 is repeated"),
        ([(0, 0), (4, 4), (4, 0), (0, 4)], "cross or touch"),
        ([(0, 0), (4, 0), (4, 4), (2, 0), (0, 4)], "cross or touch"),
        ([(0, 0), (4, 0), (2, 0)], "folds back"),
    ],
)
def test_invalid_polygons(
    vertices: list[tuple[float, float]], problem: str
) -> None:
    assert problem in (polygon_problem(vertices) or "")
    with pytest.raises(ValueError, match="region bad"):
        Region("bad", tuple(vertices))


def test_a_vertex_on_a_straight_edge_is_allowed() -> None:
    assert polygon_problem([(0, 0), (2, 0), (4, 0), (4, 4)]) is None


def test_share_of_a_square_far_from_its_border() -> None:
    assert SQUARE.share_beyond(0) == 1
    assert SQUARE.share_beyond(2.5) == pytest.approx(0.25, abs=0.01)
    assert SQUARE.share_beyond(5) == 0


def test_corridor_around_a_path() -> None:
    corridor = Corridor("c", ((0, 0), (100, 0), (100, 50)), 20)
    assert corridor.margin((50, 0)) == 10
    assert corridor.margin((50, -4)) == pytest.approx(6)
    assert corridor.margin((-10, 0)) == pytest.approx(0)  # rounded end
    assert corridor.margin((80, 30)) == pytest.approx(-10)
    assert corridor.widest_point == ((0, 0), 10)


def test_points_that_are_almost_the_same() -> None:
    corridor = Corridor("c", ((0, 0), (1e-200, 0)), 10)
    assert corridor.margin((3, 4)) == pytest.approx(0)


def test_corridor_that_comes_back_over_itself() -> None:
    there_and_back = Corridor("c", ((0, 0), (100, 0), (0, 0)), 20)
    assert there_and_back.margin((50, 5)) == pytest.approx(5)


@pytest.mark.parametrize(
    ("path", "problem"),
    [([(0, 0)], "at least 2"), ([(0, 0), (1, 1), (1, 1)], "point 2")],
)
def test_invalid_corridors(
    path: list[tuple[float, float]], problem: str
) -> None:
    with pytest.raises(ValueError, match=problem):
        Corridor("bad", tuple(path), 5)


def test_local_frame_agrees_with_the_distance_of_the_core() -> None:
    frame = LocalFrame(BASE_LAT, BASE_LON)
    lat, lon = BASE_LAT + 0.002, BASE_LON - 0.003
    east, north = frame.to_local(lat, lon)
    a = State(p=(BASE_LAT, BASE_LON, 0.0))
    b = State(p=(lat, lon, 0.0))
    distance, dx, dy = horiz_dist(a, b)
    assert (east, north) == pytest.approx((dx, dy))
    assert math.hypot(east, north) == pytest.approx(distance)
    assert frame.to_local(BASE_LAT, BASE_LON) == (0.0, 0.0)
