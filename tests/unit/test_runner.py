from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest

from mission_dt.bench import runner
from mission_dt.bench.records import TrialOutput, read_records
from mission_dt.bench.spec import ExperimentSpec, parse_spec


def make_spec(pause_s: float = 0.0) -> ExperimentSpec:
    return parse_spec(
        {
            "experiment": {"id": "T", "trial": "unused:unused"},
            "parameters": {"scale": 2.0},
            "factors": {"n": [1, 2]},
            "methods": {"names": ["a", "b"]},
            "seeds": {"evaluation": [1, 2], "calibration": [9]},
            "metrics": [{"name": "value"}],
            "execution": {"pause_s": pause_s},
        }
    )


def good_trial(
    params: Mapping[str, Any], method: str, seed: int
) -> TrialOutput:
    offset = 0.0 if method == "a" else 1.0
    return TrialOutput(
        metrics={"value": params["scale"] * params["n"] + seed + offset},
        raw={"samples": [seed, params["n"]]},
    )


def test_plan_order_calibration_first_and_methods_back_to_back() -> None:
    planned = runner.plan(make_spec())
    assert len(planned) == 2 * 2 * 3
    roles = [t.role for t in planned]
    assert roles[:4] == ["calibration"] * 4
    assert set(roles[4:]) == {"evaluation"}
    first = planned[4:8]
    assert [(t.seed, t.config["n"], t.method) for t in first] == [
        (1, 1, "a"),
        (1, 1, "b"),
        (1, 2, "a"),
        (1, 2, "b"),
    ]


def test_run_records_every_trial(tmp_path: Path) -> None:
    run_dir = runner.run(
        make_spec(), tmp_path / "run1", good_trial, progress=None
    )
    records = read_records(run_dir / runner.TRIALS)
    assert len(records) == 12
    assert all(r.status == "ok" for r in records)
    assert [r.number for r in records] == list(range(1, 13))
    r = records[0]
    assert r.metrics == {"value": 2.0 * 1 + 9}
    raw = json.loads((run_dir / "raw" / "00001.json").read_text())
    assert raw == {"samples": [9, 1]}
    manifest = json.loads((run_dir / runner.MANIFEST).read_text())
    assert manifest["experiment"] == "T"
    assert manifest["run_id"] == "run1"
    assert "machine" in manifest
    assert "code" in manifest
    assert "paho-mqtt" in manifest["packages"]


def test_run_resumes_without_repeating_trials(tmp_path: Path) -> None:
    calls: list[tuple[str, int]] = []

    def flaky(
        params: Mapping[str, Any], method: str, seed: int
    ) -> TrialOutput:
        calls.append((method, seed))
        if len(calls) == 5:
            raise KeyboardInterrupt  # simulate an interrupted run
        return good_trial(params, method, seed)

    run_dir = tmp_path / "run"
    with pytest.raises(KeyboardInterrupt):
        runner.run(make_spec(), run_dir, flaky, progress=None)
    assert len(read_records(run_dir / runner.TRIALS)) == 4
    calls.clear()
    runner.run(make_spec(), run_dir, good_trial, progress=None)
    records = read_records(run_dir / runner.TRIALS)
    assert len(records) == 12
    assert len({r.key for r in records}) == 12


def test_failures_and_exclusions_are_recorded(tmp_path: Path) -> None:
    def mixed(
        params: Mapping[str, Any], method: str, seed: int
    ) -> TrialOutput:
        if seed == 1 and method == "a":
            raise RuntimeError("broker down")
        if seed == 2 and method == "b":
            return TrialOutput(
                metrics={"value": 1.0}, exclusion="rule 2: link lost"
            )
        if seed == 9:
            return TrialOutput(metrics={"wrong": 1.0})
        return good_trial(params, method, seed)

    run_dir = runner.run(make_spec(), tmp_path / "r", mixed, progress=None)
    records = read_records(run_dir / runner.TRIALS)
    failed = [r for r in records if r.status == "failed"]
    excluded = [r for r in records if r.status == "excluded"]
    assert len(failed) == 2 + 4  # seed 1 method a (2 configs) + seed 9
    assert any("broker down" in (r.error or "") for r in failed)
    assert any("undeclared" in (r.error or "") for r in failed)
    assert len(excluded) == 2
    assert all(r.exclusion == "rule 2: link lost" for r in excluded)


def test_a_trial_must_return_trial_output(tmp_path: Path) -> None:
    def wrong(params: Mapping[str, Any], method: str, seed: int) -> Any:
        return {"value": 1.0}

    run_dir = runner.run(make_spec(), tmp_path / "r", wrong, progress=None)
    records = read_records(run_dir / runner.TRIALS)
    assert all(r.status == "failed" for r in records)
    assert "TrialOutput" in (records[0].error or "")


def test_pause_between_trials(tmp_path: Path) -> None:
    pauses: list[float] = []
    runner.run(
        make_spec(pause_s=1.5),
        tmp_path / "r",
        good_trial,
        progress=None,
        sleep=pauses.append,
    )
    assert pauses == [1.5] * 11


def test_progress_messages(tmp_path: Path) -> None:
    lines: list[str] = []
    runner.run(make_spec(), tmp_path / "r", good_trial, progress=lines.append)
    assert lines[0] == "[T] 12 trials planned, 0 already done"
    assert any("-> ok" in line for line in lines)


def test_load_trial_function() -> None:
    func = runner.load_trial_function("experiments.x0:e1_frame_time")
    assert callable(func)
    with pytest.raises(ValueError, match="not a callable"):
        runner.load_trial_function("experiments.x0:METHOD_CORE")


def test_new_run_id_format() -> None:
    import datetime as dt

    when = dt.datetime(2026, 12, 20, 13, 5, 9, tzinfo=dt.UTC)
    assert runner.new_run_id(when) == "20261220T130509Z"


def test_trial_files_are_written_beside_the_record(tmp_path: Path) -> None:
    def with_file(
        params: Mapping[str, Any], method: str, seed: int
    ) -> TrialOutput:
        return TrialOutput(
            metrics={"value": 1.0},
            files={"links.csv": f"seed,method\n{seed},{method}\n"},
        )

    run_dir = runner.run(make_spec(), tmp_path / "r", with_file, progress=None)
    text = (run_dir / runner.RAW_DIR / "00001-links.csv").read_bytes()
    assert text == b"seed,method\n9,a\n"  # no CRLF on any system
    records = read_records(run_dir / runner.TRIALS)
    assert all(r.status == "ok" for r in records)


@pytest.mark.parametrize("name", ["../up.csv", "a/b.csv", ".hidden", ""])
def test_trial_file_names_are_checked(tmp_path: Path, name: str) -> None:
    def bad_file(
        params: Mapping[str, Any], method: str, seed: int
    ) -> TrialOutput:
        return TrialOutput(metrics={"value": 1.0}, files={name: "x"})

    run_dir = runner.run(make_spec(), tmp_path / "r", bad_file, progress=None)
    records = read_records(run_dir / runner.TRIALS)
    assert all(r.status == "failed" for r in records)
    assert "invalid trial file name" in (records[0].error or "")
