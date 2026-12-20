"""Contract of the X0 trial functions, with the Paper 1 scripts stubbed.

Each trial function must return exactly the metrics its specification
declares, and pass the seed down to the agents.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

from experiments import x0
from mission_dt.bench.records import check_metrics
from mission_dt.bench.spec import load_spec

SPECS = Path(__file__).resolve().parents[2] / "experiments" / "specs"


def names(spec_file: str) -> tuple[str, ...]:
    return load_spec(SPECS / spec_file).metric_names


def test_e1_metrics_match_the_spec(monkeypatch: pytest.MonkeyPatch) -> None:
    from experiments import run_e1

    seen: dict[str, Any] = {}

    def fake(n: int, duration: float, seed: int) -> dict[str, Any]:
        seen.update(n=n, duration=duration, seed=seed)
        return {
            "frames": 240,
            "overruns": 0,
            "core_cpu_pct": 3.0,
            "stale_pct": 1.0,
            "raw_frame_compute_ms": [1.0, 2.0, 3.0],
            "raw_release_jitter_ms": [0.1, 0.2],
            "raw_telemetry_lat_ms": [0.5],
            "raw_actuation_lat_ms": [],
        }

    monkeypatch.setattr(run_e1, "run_trial", fake)
    out = x0.e1_frame_time({"n_agents": 5, "duration_s": 3}, "core", 7)
    check_metrics(out.metrics, names("x0-e1.toml"))
    assert seen == {"n": 5, "duration": 3.0, "seed": 7}
    assert out.metrics["frame_max_ms"] == 3.0
    assert out.metrics["actuation_lat_p99_ms"] == 0.0


def test_e2_metrics_match_the_spec(monkeypatch: pytest.MonkeyPatch) -> None:
    from experiments import run_e2

    def fake(n: int, duration: float, seed: int) -> dict[str, Any]:
        return {
            "frames": 320,
            "overruns": 0,
            "avoid_events": 12,
            "core_cpu_pct": 5.0,
            "raw_frame_compute_ms": [1.0, 4.0],
            "raw_swarm_lat_ms": [60.0, 70.0],
        }

    monkeypatch.setattr(run_e2, "run_e2", fake)
    out = x0.e2_swarm({"n_agents": 10, "duration_s": 4}, "core", 1)
    check_metrics(out.metrics, names("x0-e2.toml"))


def test_e3_metrics_match_the_spec(monkeypatch: pytest.MonkeyPatch) -> None:
    from experiments import run_e3

    def fake(
        loss: float, n_agents: int, duration: float, seed: int
    ) -> dict[str, Any]:
        return {
            "pos_rmse_m": 0.6,
            "pos_p99_m": None,
            "pos_max_stale_m": 3.0,
            "hdg_rmse_deg": 2.0,
            "stale_pct": 10.0,
            "lost_msgs": 10,
            "sent_msgs": 90,
        }

    monkeypatch.setattr(run_e3, "run_e3", fake)
    out = x0.e3_fidelity(
        {"loss": 0.1, "n_agents": 4, "duration_s": 3}, "core", 1
    )
    check_metrics(out.metrics, names("x0-e3.toml"))
    assert out.metrics["observed_loss"] == pytest.approx(0.1)
    assert out.metrics["pos_p99_m"] == 0.0


@pytest.mark.skipif(sys.platform == "win32", reason="E4 is POSIX only")
def test_e4_metrics_match_the_spec(monkeypatch: pytest.MonkeyPatch) -> None:
    import os

    from experiments import run_e4

    seen: dict[str, Any] = {}

    def fake(n: int) -> dict[str, Any]:
        seen["duration"] = os.environ.get("MDT_E5_DURATION")
        return {
            "cpu_pct": 2.0,
            "peak_rss_mib": 30.0,
            "frames": 24,
            "overruns": 0,
        }

    monkeypatch.setattr(run_e4, "trial", fake)
    monkeypatch.delenv("MDT_E5_DURATION", raising=False)
    out = x0.e4_resources({"n_agents": 0, "duration_s": 3}, "core", 1)
    check_metrics(out.metrics, names("x0-e4.toml"))
    assert seen["duration"] == "3.0"
    assert "MDT_E5_DURATION" not in os.environ


@pytest.mark.parametrize(
    "func",
    [x0.e1_frame_time, x0.e2_swarm, x0.e3_fidelity, x0.e4_resources],
)
def test_unknown_method_is_rejected(func: Any) -> None:
    with pytest.raises(ValueError, match="one method"):
        func({}, "other", 1)
