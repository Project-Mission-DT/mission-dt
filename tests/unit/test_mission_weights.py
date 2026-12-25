"""Weights of the objectives (mission_dt.mission.weights, ADR 0008)."""

from __future__ import annotations

import pytest

from mission_dt.mission.weights import (
    weights_from_numbers,
    weights_from_ranking,
)


def percent(weights: tuple[float, ...]) -> list[int]:
    return [round(100 * w) for w in weights]


def test_examples_of_the_formal_model() -> None:
    assert percent(weights_from_ranking(["slightly"] * 2)) == [52, 30, 17]
    assert percent(weights_from_ranking(["much", "slightly"])) == [66, 21, 13]


def test_slightly_gives_the_sum_reciprocal_weights() -> None:
    n = 5
    raw = [1 / i + (n + 1 - i) / n for i in range(1, n + 1)]
    expected = [r / sum(raw) for r in raw]
    assert weights_from_ranking(["slightly"] * 4) == pytest.approx(expected)


def test_equal_neighbours_get_equal_weights() -> None:
    assert weights_from_ranking(["equal", "equal"]) == pytest.approx(
        [1 / 3] * 3
    )
    first, second, third = weights_from_ranking(["equal", "clearly"])
    assert first == second > third


def test_a_single_objective_takes_the_whole_weight() -> None:
    assert weights_from_ranking([]) == (1.0,)


def test_unknown_importance_is_refused() -> None:
    with pytest.raises(ValueError, match="importance must be one of"):
        weights_from_ranking(["a lot"])


def test_numbers_are_scaled() -> None:
    assert weights_from_numbers([50, 30, 20]) == pytest.approx([0.5, 0.3, 0.2])


@pytest.mark.parametrize(
    ("numbers", "problem"),
    [
        ([], "no weights"),
        ([1, 2], "follow the ranking"),
        ([1, -1], "not negative"),
        ([float("nan"), 1], "finite"),
        ([0, 0], "above zero"),
    ],
)
def test_invalid_numbers(numbers: list[float], problem: str) -> None:
    with pytest.raises(ValueError, match=problem):
        weights_from_numbers(numbers)
