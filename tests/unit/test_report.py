from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest

from mission_dt.bench import report as rep
from mission_dt.bench import runner, stats
from mission_dt.bench.records import TrialOutput
from mission_dt.bench.spec import ExperimentSpec, parse_spec


def make_spec(limit: float = 100.0, floor: float = 0.0) -> ExperimentSpec:
    return parse_spec(
        {
            "experiment": {
                "id": "T",
                "title": "Test experiment",
                "question": "Is a better than b?",
                "trial": "unused:unused",
            },
            "factors": {"n": [1, 2]},
            "methods": {"names": ["a", "b"]},
            "seeds": {"evaluation": [1, 2, 3, 4, 5], "calibration": [9]},
            "metrics": [
                {"name": "err", "unit": "m", "limit": limit, "floor": floor},
                {"name": "count", "better": "none"},
            ],
            "comparisons": [
                {"method_a": "a", "method_b": "b", "metric": "err"}
            ],
            "analysis": {
                "rules": ["Declared rule."],
                "bootstrap_resamples": 500,
            },
        }
    )


def trial_with(shift: float):
    def trial(
        params: Mapping[str, Any], method: str, seed: int
    ) -> TrialOutput:
        base = 10.0 * params["n"] + seed + shift
        err = base if method == "a" else base + 2.0
        if seed == 9:
            err = 1000.0  # calibration value: must not reach summaries
        return TrialOutput(metrics={"err": err, "count": 1.0})

    return trial


def make_run(tmp_path: Path, name: str, shift: float = 0.0) -> Path:
    return runner.run(
        make_spec(), tmp_path / name, trial_with(shift), progress=None
    )


def test_build_report(tmp_path: Path) -> None:
    report = rep.build_report(make_run(tmp_path, "r1"))
    assert report["experiment"] == "T"
    assert report["counts"] == {
        "planned_evaluation": 20,
        "recorded": 24,
        "calibration": 4,
        "ok": 20,
        "excluded": 0,
        "failed": 0,
    }
    err = [s for s in report["summaries"] if s["metric"] == "err"]
    assert len(err) == 4
    assert max(s["maximum"] for s in err) < 1000.0
    assert len(report["comparisons"]) == 2
    for c in report["comparisons"]:
        assert c["estimate"] == -2.0
        assert c["n_pairs"] == 5
    assert report["limit_failures"] == []


def test_limit_failures(tmp_path: Path) -> None:
    run_dir = runner.run(
        make_spec(limit=20.0), tmp_path / "r", trial_with(0.0), progress=None
    )
    failures = rep.build_report(run_dir)["limit_failures"]
    assert failures
    assert all("required <= 20" in f for f in failures)


def test_markdown_has_every_section(tmp_path: Path) -> None:
    run_dir = make_run(tmp_path, "r1")
    report = rep.write_report(run_dir)
    md = (run_dir / "report.md").read_text(encoding="utf-8")
    assert (run_dir / "report.json").exists()
    for heading in (
        "# T: Test experiment",
        "## Rules declared before running",
        "## Trials",
        "## Summaries",
        "## Paired comparisons",
        "## Limits",
    ):
        assert heading in md
    assert "Declared rule." in md
    assert report["counts"]["ok"] == 20


def test_baseline_check(tmp_path: Path) -> None:
    base = make_run(tmp_path, "base")
    same = make_run(tmp_path, "same")
    worse = make_run(tmp_path, "worse", shift=20.0)
    assert rep.check_baseline(same, base, 0.2) == []
    failures = rep.check_baseline(worse, base, 0.2)
    assert failures
    assert all("err" in f for f in failures)
    with pytest.raises(ValueError, match="tolerance"):
        rep.check_baseline(same, base, -0.1)


def set_packages(run_dir: Path, packages: dict[str, str] | None) -> None:
    path = run_dir / runner.MANIFEST
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if packages is None:
        manifest.pop("packages", None)
    else:
        manifest["packages"] = packages
    path.write_text(json.dumps(manifest), encoding="utf-8")


def test_report_names_the_package_versions(tmp_path: Path) -> None:
    run_dir = make_run(tmp_path, "r1")
    set_packages(run_dir, {"paho-mqtt": "2.2.0", "pytest": "9.2.0"})
    md = rep.render_markdown(rep.build_report(run_dir))
    assert (
        "- Packages: paho-mqtt 2.2.0, 2 installed (list in manifest.json)"
        in md
    )
    set_packages(run_dir, None)
    md = rep.render_markdown(rep.build_report(run_dir))
    assert "- Packages: not recorded" in md


def test_package_differences(tmp_path: Path) -> None:
    base = make_run(tmp_path, "base")
    run = make_run(tmp_path, "run")
    set_packages(base, {"paho-mqtt": "2.1.0", "old": "1.0", "same": "3"})
    set_packages(run, {"paho-mqtt": "2.2.0", "new": "0.1", "same": "3"})
    assert rep.package_differences(run, base) == [
        "new 0.1 installed, absent from the baseline",
        "old absent, 1.0 in the baseline",
        "paho-mqtt 2.2.0, baseline 2.1.0",
    ]
    assert rep.package_differences(base, base) == []
    set_packages(base, None)
    assert rep.package_differences(run, base) == [
        "package versions not recorded in both runs"
    ]


def test_load_run_needs_a_manifest(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        rep.load_run(tmp_path)


SESSION_SHIFTS = (0.0, 0.5, -0.5, 1.0, -1.0)


def make_sessions(tmp_path: Path) -> Path:
    batch = tmp_path / "batch"
    for k, shift in enumerate(SESSION_SHIFTS, start=1):
        runner.run(
            make_spec(),
            batch / f"s{k:02d}" / "T" / "run",
            trial_with(shift),
            progress=None,
        )
    return batch


def test_check_baseline_against_sessions(tmp_path: Path) -> None:
    batch = make_sessions(tmp_path)
    # The session medians of err differ by the shifts (sd 0.79); the 99 %
    # prediction half-width for one new session is about 4.0.
    close = make_run(tmp_path, "close", shift=0.8)
    assert rep.check_baseline(close, [batch]) == []
    worse = make_run(tmp_path, "worse", shift=5.0)
    failures = rep.check_baseline(worse, [batch])
    assert failures
    assert all("prediction bound of 5 sessions" in f for f in failures)
    assert all(" err:" in f for f in failures)
    better = make_run(tmp_path, "better", shift=-5.0)
    assert rep.check_baseline(better, [batch]) == []


def test_floor_keeps_small_worsening_out(tmp_path: Path) -> None:
    batch = make_sessions(tmp_path)
    worse = runner.run(
        make_spec(floor=10.0),
        tmp_path / "worse_with_floor",
        trial_with(5.0),
        progress=None,
    )
    assert rep.check_baseline(worse, [batch]) == []
    single = make_run(tmp_path, "single")
    slightly = runner.run(
        make_spec(floor=10.0),
        tmp_path / "slightly",
        trial_with(4.0),
        progress=None,
    )
    # One baseline run: 20 % of about 13 is 2.6, but the floor is 10.
    assert rep.check_baseline(slightly, single, 0.2) == []


def test_baseline_folder_search_leaves_the_run_out(tmp_path: Path) -> None:
    batch = make_sessions(tmp_path)
    inside = batch / "s01" / "T" / "run"
    runs = rep.find_runs([batch], experiment="T", exclude=inside)
    assert len(runs) == len(SESSION_SHIFTS) - 1
    assert inside.resolve() not in runs
    assert rep.check_baseline(inside, [batch]) == []


def test_find_runs_filters_by_experiment(tmp_path: Path) -> None:
    batch = make_sessions(tmp_path)
    other = batch / "s01" / "T" / "run" / runner.MANIFEST
    manifest = json.loads(other.read_text(encoding="utf-8"))
    manifest["experiment"] = "OTHER"
    other.write_text(json.dumps(manifest), encoding="utf-8")
    assert len(rep.find_runs([batch], experiment="T")) == 4
    assert len(rep.find_runs([batch], experiment="OTHER")) == 1
    assert len(rep.find_runs([batch])) == 5
    with pytest.raises(FileNotFoundError):
        rep.find_runs([tmp_path / "missing"])


def test_check_baseline_needs_a_baseline_run(tmp_path: Path) -> None:
    run_dir = make_run(tmp_path, "alone")
    (tmp_path / "empty").mkdir()
    with pytest.raises(ValueError, match="no baseline run"):
        rep.check_baseline(run_dir, [tmp_path / "empty"])


def test_session_summary(tmp_path: Path) -> None:
    batch = make_sessions(tmp_path)
    runs = rep.find_runs([batch])
    summary = rep.session_summary(runs)
    assert summary["experiment"] == "T"
    assert summary["k"] == len(SESSION_SHIFTS)
    row = next(
        r
        for r in summary["rows"]
        if r["metric"] == "err"
        and r["method"] == "a"
        and json.loads(r["config"]) == {"n": 1}
    )
    assert row["mean"] == pytest.approx(13.0)
    assert row["half_width"] == pytest.approx(
        stats.session_spread(
            [13.0 + s for s in SESSION_SHIFTS], rep.DEFAULT_LEVEL
        ).half_width
    )
    assert all(not s["run_dir"].startswith("/") for s in summary["sessions"])
    written = rep.write_session_summaries([batch], tmp_path / "out")
    assert [w.name for w in written] == ["sessions-T.md"]
    md = written[0].read_text(encoding="utf-8")
    assert "# T over 5 sessions" in md
    assert "| n=1 | a | err (m) | 5 |" in md
    data = json.loads((tmp_path / "out" / "sessions-T.json").read_text())
    assert data["k"] == 5
    # Paths relative to the summary's folder: no machine folders.
    assert str(tmp_path) not in json.dumps(data)
    assert data["sessions"][0]["run_dir"] == "../batch/s01/T/run"
    with pytest.raises(ValueError, match="no sessions"):
        rep.session_summary([])


def test_confirm_deviations(tmp_path: Path) -> None:
    batch = make_sessions(tmp_path)
    worse_a = make_run(tmp_path, "worse_a", shift=5.0)
    worse_b = make_run(tmp_path, "worse_b", shift=6.0)
    fine = make_run(tmp_path, "fine", shift=0.2)
    confirmed, unconfirmed = rep.confirm_deviations(worse_a, worse_b, [batch])
    assert confirmed
    assert unconfirmed == []
    confirmed, unconfirmed = rep.confirm_deviations(worse_a, fine, [batch])
    assert confirmed == []
    assert unconfirmed
    assert rep.confirm_deviations(fine, worse_a, [batch]) == ([], [])


def test_confirm_deviations_needs_the_same_code(tmp_path: Path) -> None:
    batch = make_sessions(tmp_path)
    a = make_run(tmp_path, "a", shift=5.0)
    b = make_run(tmp_path, "b", shift=5.0)
    with pytest.raises(ValueError, match="another session"):
        rep.confirm_deviations(a, a, [batch])
    path = b / runner.MANIFEST
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["code"] = {"commit": "0000000", "dirty": False}
    path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="code commit"):
        rep.confirm_deviations(a, b, [batch])
