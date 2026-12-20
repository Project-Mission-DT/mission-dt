from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest

from mission_dt.bench import report as rep
from mission_dt.bench import runner
from mission_dt.bench.records import TrialOutput
from mission_dt.bench.spec import ExperimentSpec, parse_spec


def make_spec(limit: float = 100.0) -> ExperimentSpec:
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
                {"name": "err", "unit": "m", "limit": limit},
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
