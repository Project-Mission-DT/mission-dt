"""What X1 learns about the confidence, and how it is scored."""

from __future__ import annotations

import json
import math
from random import Random
from typing import Any

import pytest

from experiments.x1.chance_findings import (
    bins_of,
    calibration_error,
    confidence,
    difference,
    totals_of,
)
from experiments.x1.chances import (
    ANNOUNCED,
    CONSTANT,
    CORRECTED,
    EXACT,
    MAIN,
    MEASURED,
    NOW,
    RECEIVER,
    UNIFORM,
    Case,
    Learned,
    announced_course,
    counts_of,
    learn,
    score_cases,
    sensor_of,
)
from experiments.x1.conditions import CONDITIONS
from experiments.x1.moves import Itinerary, Speeds, fixed
from experiments.x1.scenario import scenario
from mission_dt.monitor import Report
from mission_dt.monitor.calibration import Logistic
from mission_dt.monitor.confidence import AGES, Deviations

STILL = Deviations(
    {"boat": ()}, ({"boat": [[(0.0, 0.0, 0.0)] * AGES]},) * 2, ("c-1", "c-2")
)


def test_the_conditions_with_a_number() -> None:
    names = {c.name for c in MAIN}
    assert len(names) == 11
    assert not any(n.endswith("-precise") for n in names)
    left_out = {c.name for c in CONDITIONS if sensor_of(c) is None}
    assert {"rates-75", "rates-50", "receiver-fast"} <= left_out
    assert [c.name for c in MAIN if sensor_of(c) == RECEIVER] == ["receiver"]


# ---------------------------------------------------- the announced move
def test_only_moves_that_started_are_announced() -> None:
    path = Itinerary(fixed((0.0, 0.0, 10.0)))
    end = path.go(fixed((50.0, 0.0, 10.0)), 20.0, Speeds(5.0))
    path.go(fixed((0.0, 0.0, 10.0)), end + 10.0, Speeds(5.0))
    before, during = path.announced(19.0), path.announced(21.0)
    assert before.place(end) == (0.0, 0.0, 10.0)
    assert during.place(end) == path.place(end)
    late = end + 60.0
    assert during.place(late) == (50.0, 0.0, 10.0)
    assert path.place(late) == (0.0, 0.0, 10.0)


def test_the_announced_course_starts_at_the_report() -> None:
    kinds = ("area-returns", "path-drift", "altitude-high")
    content = {"flight": {"seed": 5, "kinds": kinds}}
    course = announced_course(content)
    path = scenario(5, kinds).paths["g2-quad1"]
    seen = Report(50.0, 1, 7.0, -3.0, 20.0, (1.0, 1.0))
    assert course("g2-quad1", seen, 50.0) == pytest.approx((7.0, -3.0, 20.0))
    a, b = path.place(50.0), path.announced(50.0).place(60.0)
    expected = (7 + b[0] - a[0], -3 + b[1] - a[1], 20 + b[2] - a[2])
    assert course("g2-quad1", seen, 60.0) == pytest.approx(expected)


# ------------------------------------------------------------- learning
def cases_from(draw: Random, real: Logistic, kind: str = "path") -> list[Case]:
    found = []
    for _ in range(20):
        said = draw.choice((0.02, 0.2, 0.6, 0.9, 0.98))
        found.append(
            Case(
                NOW,
                kind,
                {MEASURED: said, UNIFORM: 0.5, ANNOUNCED: said},
                draw.random() < real(said),
            )
        )
    return found


def test_equal_readings_are_counted_together() -> None:
    case = Case(NOW, "path", {MEASURED: 0.25, UNIFORM: None}, True)
    other = Case(NOW, "path", {MEASURED: 0.25, UNIFORM: 0.5}, False)
    counts = counts_of([case, case, other])
    assert counts[MEASURED][NOW]["path"] == {"0.250000": (3, 2)}
    assert counts[UNIFORM][NOW]["path"] == {"0.500000": (1, 0)}


def test_the_correction_makes_new_flights_better() -> None:
    draw, real = Random(11), Logistic(0.4, 0.5)
    counts = {
        f"c-{i}": json.loads(json.dumps(counts_of(cases_from(draw, real))))
        for i in range(80)
    }
    learned = learn({EXACT: STILL}, {EXACT: counts})
    after = Learned.of(json.loads(json.dumps(learned.to_content())))
    assert after == learned
    assert learned.corrections[EXACT][NOW]["path"].slope < 0.7
    share = learned.constants[EXACT][NOW]["path"]
    cases = [c for _ in range(50) for c in cases_from(draw, real)]
    assert share == pytest.approx(
        sum(c.met for c in cases) / len(cases), abs=0.05
    )
    ways = score_cases(cases, learned, EXACT)[NOW]["path"]
    error = {way: total["error"] for way, total in ways.items()}
    assert error[CORRECTED] < error[MEASURED]
    assert error[CORRECTED] < error[CONSTANT]


def test_leaving_a_flight_out() -> None:
    kept = Learned({EXACT: STILL}).without("c-1").deviations[EXACT]
    assert kept.flights == ("c-2",)


def test_scores_are_sums_of_squared_errors() -> None:
    learned = Learned({}, constants={EXACT: {NOW: {"path": 0.75}}})
    cases = [
        Case(NOW, "path", {MEASURED: 0.9, UNIFORM: 0.5}, True),
        Case(NOW, "path", {MEASURED: None, UNIFORM: 1.0}, False),
    ]
    ways = score_cases(cases, learned, EXACT)[NOW]["path"]
    assert ANNOUNCED not in ways
    assert ways[CORRECTED]["silent"] == 1
    assert ways[CORRECTED]["error"] == pytest.approx(0.01)
    assert ways[UNIFORM]["error"] == pytest.approx(1.25)
    # Only the first case is fair to both.
    assert ways[UNIFORM]["paired"] == pytest.approx([1, 0.25, 0.01])
    assert ways[CONSTANT]["error"] == pytest.approx(0.0625 + 0.5625)
    assert ways[UNIFORM]["bins"][9] == [1, 1.0, 0]  # 100% is in the last
    assert ways[CORRECTED]["bins"][9] == [1, pytest.approx(0.9), 1]


# --------------------------------------------------------------- report
def judged(cases: list[Case], learned: Learned) -> dict[str, Any]:
    return {
        "runs": [
            {
                "condition": "outage-5",
                "method": "twin",
                "confidence": score_cases(cases, learned, EXACT),
            },
            {"condition": "outage-5", "method": "last_report"},
        ]
    }


def test_the_error_of_a_flight_weighs_the_types_alike() -> None:
    learned = Learned({}, constants={EXACT: {NOW: {"a": 1.0, "b": 0.0}}})
    many = [Case(NOW, "a", {MEASURED: 0.5, UNIFORM: 1.0}, True)] * 99
    one = [Case(NOW, "b", {MEASURED: 0.5, UNIFORM: 1.0}, False)]
    flight = totals_of(judged(many + one, learned), NOW, ["outage-5"])
    assert difference(flight, UNIFORM) == pytest.approx((0.25 - 0.75) / 2)
    assert difference(flight, CONSTANT) == pytest.approx(0.25)
    assert totals_of(judged(many, learned), NOW, ["loss-10"]) == {}


def test_the_calibration_error_is_known() -> None:
    """Says 80% and is right in one half: 0.3 of error."""
    learned = Learned({}, constants={EXACT: {NOW: {"a": 0.5}}})
    cases = [
        Case(NOW, "a", {MEASURED: 0.8, UNIFORM: 0.5}, i % 2 == 0)
        for i in range(40)
    ]
    flights = [totals_of(judged(cases, learned), NOW, ["outage-5"])] * 3
    assert calibration_error(flights, ["a"]) == pytest.approx(0.3)
    assert calibration_error(flights, ["a"], CONSTANT) == pytest.approx(0)
    bins = bins_of(flights, "a")
    assert bins[8] == pytest.approx([3.0, 0.8, 0.5])
    assert calibration_error(flights, ["missing"]) is None


def test_the_report_names_every_way() -> None:
    draw, real = Random(2), Logistic()
    learned = Learned({}, constants={EXACT: {NOW: {"path": 0.6}}})
    flights = [judged(cases_from(draw, real), learned) for _ in range(12)]
    text = "\n\n".join(confidence(flights))
    assert "### Confidence of the present verdicts" in text
    assert "whole flight" not in text  # nothing was read at the end
    assert "twin less constant" in text
    assert "twin less announced" in text
    assert "alone" in text
    assert not math.isnan(float(text.split("mean of the types | ")[-1][:5]))
    assert confidence([{"runs": []}]) == []
