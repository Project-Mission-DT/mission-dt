"""X0 quick runs end to end: specification, runner, report and check."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from mission_dt.bench.cli import main

SPECS = Path(__file__).resolve().parents[2] / "experiments" / "specs"
PARTS = ["x0-e1.toml", "x0-e2.toml", "x0-e3.toml"]
if sys.platform != "win32":
    PARTS.append("x0-e4.toml")

pytestmark = pytest.mark.usefixtures("broker")


@pytest.mark.parametrize("spec", PARTS)
def test_quick_x0_part(spec: str, tmp_path: Path) -> None:
    status = main(
        ["run", str(SPECS / spec), "--quick", "--out", str(tmp_path)]
    )
    run_dirs = [p for p in tmp_path.glob("*/*") if p.is_dir()]
    assert len(run_dirs) == 1
    report = json.loads((run_dirs[0] / "report.json").read_text())
    assert report["quick"] is True
    assert report["counts"]["failed"] == 0, report["failures"]
    assert report["counts"]["ok"] == report["counts"]["planned_evaluation"]
    assert status == 0, report["limit_failures"]
    assert main(["check", str(run_dirs[0])]) == 0
