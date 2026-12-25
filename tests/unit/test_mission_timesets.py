"""Sets of instants with open and closed limits."""

from __future__ import annotations

from mission_dt.mission.timesets import TimeSet, at_least

DAY = TimeSet.closed([(0.0, 10.0)])


def test_limits_are_exact() -> None:
    closed = TimeSet.closed([(2.0, 4.0)])
    outside = closed.missing_in(DAY)
    assert closed.contains(2.0)
    assert closed.contains(4.0)
    assert not outside.contains(2.0)
    assert not outside.contains(4.0)
    assert outside.contains(1.999)
    assert outside.missing_in(DAY) == closed
    assert (closed | outside) == DAY
    assert not (closed & outside)


def test_a_single_instant_is_a_set() -> None:
    instant = TimeSet.closed([(5.0, 5.0)])
    assert instant
    assert instant.contains(5.0)
    holed = instant.missing_in(DAY)
    assert not holed.contains(5.0)
    assert len(holed.spans) == 2
    assert (holed | instant) == DAY


def test_sets_that_meet_are_joined_and_empty_ones_dropped() -> None:
    assert TimeSet.closed([(3.0, 5.0), (0.0, 3.0)]).spans == (
        ((0.0, 0), (5.0, 1)),
    )
    assert not TimeSet.closed([(1.0, 0.0)])
    assert TimeSet(()).first is None
    assert TimeSet(()).missing_in(DAY) == DAY


def test_counting_sets() -> None:
    a = TimeSet.closed([(0.0, 4.0)])
    b = TimeSet.closed([(4.0, 8.0)])
    c = TimeSet.closed([(3.0, 5.0)])
    assert at_least(2, (a, b, c)) == TimeSet.closed([(3.0, 5.0)])
    assert at_least(3, (a, b, c)) == TimeSet.closed([(4.0, 4.0)])
    assert at_least(1, (a, b, c)) == TimeSet.closed([(0.0, 8.0)])


def test_instants_with_an_answer_in_time() -> None:
    answers = TimeSet.closed([(5.0, 6.0)])
    assert answers.before(2.0) == TimeSet.closed([(3.0, 6.0)])
    late = TimeSet.of([((5.0, 1), (6.0, 0))]).before(2.0)
    assert not late.contains(3.0)  # the answer comes just after 5
    assert late.contains(3.001)
