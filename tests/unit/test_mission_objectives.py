"""Conditions and time windows (mission_dt.mission.objectives)."""

from __future__ import annotations

import pytest

from mission_dt.mission.geometry import Region
from mission_dt.mission.objectives import (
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
    Or,
    ReachedBefore,
    ReachedLog,
    Respond,
    TimeWindow,
    VehicleState,
    atoms,
    holds,
    needs_absolute_position,
    vehicles_of,
)

AREA = Region("area", ((0, 0), (100, 0), (100, 100), (0, 100)))
STATES = {
    "a": VehicleState(10, 10, 0, {"battery": 15.0}),
    "b": VehicleState(13, 14, 12),
    "c": VehicleState(-5, 50),
}
WHOLE = TimeWindow(((0.0, 60.0),))


@pytest.mark.parametrize(
    ("atom", "margin"),
    [
        (Inside("a", AREA), 10),
        (Inside("c", AREA), -5),
        (Apart("a", "b", 10), 3),  # 3, 4 and 12 m give 13 m
        (Near("a", "b", 10), -3),
        (AtLeast("a", "battery", 14), 1),
        (AtMost("b", "altitude", 10), -2),
    ],
)
def test_margins(atom: Inside, margin: float) -> None:
    assert atom.margin(STATES) == pytest.approx(margin)
    assert holds(atom, STATES) is (margin >= 0)


def test_the_limit_itself_satisfies_the_condition() -> None:
    assert holds(Apart("a", "b", 13), STATES)
    assert holds(Near("a", "b", 13), STATES)


@pytest.mark.parametrize(
    ("condition", "expected"),
    [
        (Not(Inside("c", AREA)), True),
        (And((Inside("a", AREA), Inside("c", AREA))), False),
        (Or((Inside("a", AREA), Inside("c", AREA))), True),
        (CountAtLeast(2, tuple(Inside(v, AREA) for v in "abc")), True),
        (CountAtLeast(3, tuple(Inside(v, AREA) for v in "abc")), False),
    ],
)
def test_combinations(condition: Condition, expected: bool) -> None:
    assert holds(condition, STATES) is expected


HALFWAY = Region("halfway", ((40, 0), (60, 0), (60, 20), (40, 20)))
LOW = AtMost("a", "battery", 14)
PAST_HALFWAY = ReachedBefore("a", HALFWAY, LOW)


def _follow(track: list[tuple[float, float]]) -> list[bool]:
    """Answers along (east, battery) pairs, one for each instant."""
    log = ReachedLog([Respond(WHOLE, And((LOW, PAST_HALFWAY)), LOW, 9)])
    answers = []
    for east, battery in track:
        states = {"a": VehicleState(east, 10, 0, {"battery": battery})}
        log.update(states)
        answers.append(holds(PAST_HALFWAY, states, log))
    return answers


@pytest.mark.parametrize(
    ("track", "answers"),
    [
        ([(0, 15), (50, 15), (90, 13)], [False, True, True]),
        # Low before halfway: passing there later changes nothing.
        ([(0, 15), (30, 13), (50, 13)], [False, False, False]),
        # The battery reads better again: the first time still decides.
        ([(30, 13), (30, 15), (50, 15)], [False, False, False]),
        # Both at the same instant: the place counts.
        ([(0, 15), (50, 13)], [False, True]),
    ],
)
def test_place_reached_before_an_event(
    track: list[tuple[float, float]], answers: list[bool]
) -> None:
    assert _follow(track) == answers


def test_the_past_needs_a_log() -> None:
    with pytest.raises(ValueError, match="log of the past"):
        holds(Not(PAST_HALFWAY), STATES)


def test_window_joins_and_sorts() -> None:
    window = TimeWindow.of([(20, 30), (0, 10), (10, 15)])
    assert window.intervals == ((0, 15), (20, 30))
    assert (window.start, window.end, window.length) == (0, 30, 25)
    assert window.contains(15)
    assert not window.contains(16)


@pytest.mark.parametrize(
    "bad", [[], [(5, 1)], [(0, float("inf"))], [(float("nan"), 1)]]
)
def test_invalid_windows(bad: list[tuple[float, float]]) -> None:
    with pytest.raises(ValueError, match="window"):
        TimeWindow.of(bad)


@pytest.mark.parametrize(
    ("taken", "left"),
    [
        ([(20, 30)], ((0, 20), (30, 60))),
        ([(0, 10)], ((10, 60),)),
        ([(50, 90)], ((0, 50),)),
        ([(70, 90)], ((0, 60),)),
        ([(10, 20), (30, 40)], ((0, 10), (20, 30), (40, 60))),
    ],
)
def test_taking_maneuvers_out(
    taken: list[tuple[float, float]], left: tuple[tuple[float, float], ...]
) -> None:
    rest = WHOLE.without(TimeWindow.of(taken))
    assert rest is not None
    assert rest.intervals == left


def test_nothing_left_after_a_maneuver_over_the_whole_window() -> None:
    assert WHOLE.without(TimeWindow(((0.0, 60.0),))) is None


def test_overlap() -> None:
    assert WHOLE.overlaps(TimeWindow(((60.0, 70.0),)))
    assert not WHOLE.overlaps(TimeWindow(((61.0, 70.0),)))


def test_vehicles_and_atoms_of_a_formula() -> None:
    formula = AllOf(
        (
            Always(WHOLE, And((Inside("b", AREA), Apart("a", "b", 5)))),
            Eventually(WHOLE, Not(Inside("a", AREA))),
            Respond(WHOLE, AtMost("c", "battery", 14), Inside("c", AREA), 9),
        )
    )
    assert vehicles_of(formula) == ("b", "a", "c")
    assert len(list(atoms(formula))) == 5


def test_objectives_that_a_forged_position_can_mislead() -> None:
    assert not needs_absolute_position(Always(WHOLE, Apart("a", "b", 5)))
    assert not needs_absolute_position(AtLeast("a", "battery", 14))
    assert needs_absolute_position(AtLeast("a", "altitude", 14))
    assert needs_absolute_position(
        Always(WHOLE, Or((Near("a", "b", 5), Inside("a", AREA))))
    )
