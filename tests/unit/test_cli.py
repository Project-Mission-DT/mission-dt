from __future__ import annotations

import json
import shutil
import sys
import textwrap
from pathlib import Path

import pytest

from mission_dt.bench.cli import main

TRIAL_MODULE = """
from mission_dt.bench.records import TrialOutput

def trial(params, method, seed):
    return TrialOutput(metrics={"value": float(params["n"] * seed)})
"""

SPEC = """
[experiment]
id = "CLI"
trial = "cli_trials_for_test:trial"

[factors]
n = [1, 2]

[methods]
names = ["only"]

[seeds]
evaluation = [1, 2]

[[metrics]]
name = "value"
limit = {limit}

[quick]
seeds = {{ evaluation = [1] }}
"""


@pytest.fixture
def spec_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    (tmp_path / "cli_trials_for_test.py").write_text(
        textwrap.dedent(TRIAL_MODULE), encoding="utf-8"
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    sys.modules.pop("cli_trials_for_test", None)

    def make(limit: float) -> Path:
        path = tmp_path / f"spec_{int(limit)}.toml"
        path.write_text(SPEC.format(limit=limit), encoding="utf-8")
        return path

    return make


def test_run_report_and_check(
    spec_file, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "results"
    assert main(["run", str(spec_file(100)), "--out", str(out)]) == 0
    run_dirs = list((out / "CLI").iterdir())
    assert len(run_dirs) == 1
    run_dir = run_dirs[0]
    assert (run_dir / "report.md").exists()
    assert main(["report", str(run_dir)]) == 0
    assert "## Summaries" in capsys.readouterr().out
    assert main(["check", str(run_dir)]) == 0
    assert "PASS" in capsys.readouterr().out
    assert main(["check", str(run_dir), "--baseline", str(run_dir)]) == 0


def test_check_notes_package_differences(
    spec_file, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "results"
    assert main(["run", str(spec_file(100)), "--out", str(out)]) == 0
    run_dir = next((out / "CLI").iterdir())
    base = tmp_path / "baseline"
    shutil.copytree(run_dir, base)
    path = base / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["packages"]["paho-mqtt"] = "0.0.1"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    capsys.readouterr()
    assert main(["check", str(run_dir), "--baseline", str(base)]) == 0
    text = capsys.readouterr().out
    assert "NOTE: paho-mqtt" in text
    assert "baseline 0.0.1" in text
    assert "PASS" in text


def test_sessions_and_check_against_a_batch(
    spec_file, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    batch = tmp_path / "batch"
    for k in (1, 2, 3):
        out = batch / f"s{k}"
        assert main(["run", str(spec_file(100)), "--out", str(out)]) == 0
    capsys.readouterr()
    assert main(["sessions", str(batch)]) == 0
    text = capsys.readouterr().out
    assert "[CLI] 3 sessions" in text
    assert (batch / "sessions-CLI.md").exists()
    run_dir = next((batch / "s1" / "CLI").iterdir())
    assert main(["check", str(run_dir), "--baseline", str(batch)]) == 0
    assert "no regression" in capsys.readouterr().out
    assert main(["sessions", str(tmp_path / "missing")]) == 2
    (tmp_path / "empty").mkdir()
    assert main(["sessions", str(tmp_path / "empty")]) == 2
    assert (
        main(["check", str(run_dir), "--baseline", str(tmp_path / "empty")])
        == 2
    )


def scale_values(run_dir: Path, factor: float) -> None:
    """Multiply every recorded value of a run (a stand-in for a slower run)."""
    path = run_dir / "trials.jsonl"
    lines = []
    for line in path.read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        record["metrics"] = {
            k: v * factor for k, v in record["metrics"].items()
        }
        lines.append(json.dumps(record))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_check_asks_for_a_confirmation_session(
    spec_file, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    batch = tmp_path / "batch"
    for k, factor in enumerate((1.0, 1.02, 0.98), start=1):
        out = batch / f"s{k}"
        assert main(["run", str(spec_file(1000)), "--out", str(out)]) == 0
        scale_values(next((out / "CLI").iterdir()), factor)
    runs = {}
    for name, factor in (("slow1", 3.0), ("slow2", 3.0), ("fine", 1.0)):
        out = tmp_path / name
        assert main(["run", str(spec_file(1000)), "--out", str(out)]) == 0
        runs[name] = next((out / "CLI").iterdir())
        scale_values(runs[name], factor)
    capsys.readouterr()
    slow1, slow2, fine = (str(runs[n]) for n in ("slow1", "slow2", "fine"))
    assert main(["check", slow1, "--baseline", str(batch)]) == 3
    assert "SUSPECT: run a second session" in capsys.readouterr().out
    assert (
        main(["check", slow1, "--baseline", str(batch), "--confirm", slow2])
        == 1
    )
    assert "FAIL: regression confirmed" in capsys.readouterr().out
    assert (
        main(["check", slow1, "--baseline", str(batch), "--confirm", fine])
        == 0
    )
    text = capsys.readouterr().out
    assert "NOTE: not confirmed by the second session" in text
    assert "PASS" in text
    assert main(["check", fine, "--baseline", str(batch)]) == 0
    assert main(["check", slow1, "--confirm", slow2]) == 2
    assert (
        main(["check", slow1, "--baseline", str(batch), "--confirm", slow1])
        == 2
    )


def test_run_fails_when_a_limit_breaks(spec_file, tmp_path: Path) -> None:
    out = tmp_path / "results"
    assert main(["run", str(spec_file(1)), "--out", str(out)]) == 1
    run_dir = next((out / "CLI").iterdir())
    assert main(["check", str(run_dir)]) == 1


def test_quick_run_uses_overrides(spec_file, tmp_path: Path) -> None:
    out = tmp_path / "scratch"
    args = ["run", str(spec_file(100)), "--quick", "--out", str(out)]
    assert main(args) == 0
    run_dir = next((out / "CLI").iterdir())
    lines = (run_dir / "trials.jsonl").read_text().splitlines()
    assert len(lines) == 2  # 2 configurations x 1 seed


def test_resume(spec_file, tmp_path: Path) -> None:
    run_dir = tmp_path / "resumed"
    args = ["run", str(spec_file(100)), "--resume", str(run_dir)]
    assert main(args) == 0
    assert main(args) == 0
    lines = (run_dir / "trials.jsonl").read_text().splitlines()
    assert len(lines) == 4


def test_bad_spec_returns_2(tmp_path: Path) -> None:
    bad = tmp_path / "bad.toml"
    bad.write_text("[experiment]\nid = 'x'\n", encoding="utf-8")
    assert main(["run", str(bad)]) == 2
