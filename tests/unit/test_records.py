from __future__ import annotations

import math
from pathlib import Path

import pytest

from mission_dt.bench.records import (
    TrialRecord,
    append_record,
    check_metrics,
    config_key,
    read_records,
)


def make(number: int = 1) -> TrialRecord:
    return TrialRecord(
        number=number,
        experiment="X0-E1",
        run_id="20261220T000000Z",
        config={"n_agents": 5, "loss": 0.1},
        method="core",
        seed=3,
        role="evaluation",
        status="ok",
        metrics={"frame_p99_ms": 1.5},
        started_utc="2026-12-20T00:00:00+00:00",
        duration_s=3.2,
        notes={"seeded_agents": True},
    )


def test_json_round_trip() -> None:
    r = make()
    assert TrialRecord.from_json(r.to_json()) == r


def test_config_key_ignores_key_order() -> None:
    assert config_key({"a": 1, "b": 2}) == config_key({"b": 2, "a": 1})
    assert make().key == (config_key(make().config), "core", 3, "evaluation")


def test_append_and_read(tmp_path: Path) -> None:
    path = tmp_path / "trials.jsonl"
    assert read_records(path) == []
    append_record(path, make(1))
    append_record(path, make(2))
    assert [r.number for r in read_records(path)] == [1, 2]


def test_check_metrics_accepts_declared_finite_numbers() -> None:
    check_metrics({"a": 1, "b": 2.5}, ("a", "b"))


@pytest.mark.parametrize(
    ("metrics", "message"),
    [
        ({"a": 1.0}, "missing"),
        ({"a": 1.0, "b": 2.0, "c": 3.0}, "undeclared"),
        ({"a": 1.0, "b": math.nan}, "not finite"),
        ({"a": 1.0, "b": math.inf}, "not finite"),
        ({"a": 1.0, "b": "x"}, "not a number"),
        ({"a": 1.0, "b": True}, "not a number"),
    ],
)
def test_check_metrics_rejects(metrics: dict, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        check_metrics(metrics, ("a", "b"))


def test_records_reject_nan_on_serialisation() -> None:
    r = make()
    bad = TrialRecord(**{**r.__dict__, "metrics": {"x": math.nan}})
    with pytest.raises(ValueError, match="Out of range"):
        bad.to_json()
