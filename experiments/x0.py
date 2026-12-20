"""Trial functions of X0, which checks the performance of Paper 1.

Trial functions for the experiment runner (``mission_dt.bench``). They
call the Paper 1 scripts E1 to E4 unchanged, except for an optional seed
that makes the virtual agents reproducible, and return the scalar
metrics of one trial. X0 runs again after every package, so that no new
layer breaks the 125 ms frame unnoticed.

Every function needs a Mosquitto broker on 127.0.0.1:1883, as E1 to E4.
Percentiles follow the rank rule of the Paper 1 scripts
(``mission_dt.bench.stats.rank_percentile``).
"""

from __future__ import annotations

import os
from collections.abc import Mapping, Sequence
from typing import Any

from mission_dt.bench.records import TrialOutput
from mission_dt.bench.stats import rank_percentile

METHOD_CORE = "core"


def _check_method(method: str) -> None:
    if method != METHOD_CORE:
        raise ValueError(f"X0 has one method, {METHOD_CORE!r}: {method!r}")


def _p(values: Sequence[float], q: float) -> float:
    return rank_percentile(values, q) if values else 0.0


def e1_frame_time(
    params: Mapping[str, Any], method: str, seed: int
) -> TrialOutput:
    """E1: frame compute time with N virtual agents (no separation)."""
    _check_method(method)
    from experiments import run_e1

    r = run_e1.run_trial(
        int(params["n_agents"]),
        duration=float(params["duration_s"]),
        seed=seed,
    )
    frames = r["raw_frame_compute_ms"]
    metrics = {
        "frames": float(r["frames"]),
        "overruns": float(r["overruns"]),
        "frame_p50_ms": _p(frames, 50),
        "frame_p99_ms": _p(frames, 99),
        "frame_max_ms": max(frames) if frames else 0.0,
        "release_jitter_p99_ms": _p(r["raw_release_jitter_ms"], 99),
        "telemetry_lat_p99_ms": _p(r["raw_telemetry_lat_ms"], 99),
        "actuation_lat_p99_ms": _p(r["raw_actuation_lat_ms"], 99),
        "core_cpu_pct": float(r["core_cpu_pct"]),
        "stale_pct": float(r["stale_pct"]),
    }
    return TrialOutput(metrics=metrics, raw={"frame_compute_ms": frames})


def e2_swarm(params: Mapping[str, Any], method: str, seed: int) -> TrialOutput:
    """E2: reaction latency of the separation rule with N agents."""
    _check_method(method)
    from experiments import run_e2

    r = run_e2.run_e2(
        int(params["n_agents"]),
        duration=float(params["duration_s"]),
        seed=seed,
    )
    frames = r["raw_frame_compute_ms"]
    lat = r["raw_swarm_lat_ms"]
    metrics = {
        "frames": float(r["frames"]),
        "overruns": float(r["overruns"]),
        "avoid_events": float(r["avoid_events"]),
        "frame_p99_ms": _p(frames, 99),
        "swarm_lat_p50_ms": _p(lat, 50),
        "swarm_lat_p99_ms": _p(lat, 99),
        "core_cpu_pct": float(r["core_cpu_pct"]),
    }
    return TrialOutput(metrics=metrics, raw={"swarm_lat_ms": lat})


def e3_fidelity(
    params: Mapping[str, Any], method: str, seed: int
) -> TrialOutput:
    """E3: fidelity of the twin's positions under random message loss."""
    _check_method(method)
    from experiments import run_e3

    r = run_e3.run_e3(
        float(params["loss"]),
        n_agents=int(params["n_agents"]),
        duration=float(params["duration_s"]),
        seed=seed,
    )
    lost, sent = r["lost_msgs"], r["sent_msgs"]
    metrics = {
        "pos_rmse_m": float(r["pos_rmse_m"]),
        "pos_p99_m": float(r["pos_p99_m"] or 0.0),
        "pos_max_stale_m": float(r["pos_max_stale_m"]),
        "hdg_rmse_deg": float(r["hdg_rmse_deg"]),
        "stale_pct": float(r["stale_pct"]),
        "observed_loss": lost / max(1, lost + sent),
    }
    return TrialOutput(metrics=metrics)


def e4_resources(
    params: Mapping[str, Any], method: str, seed: int
) -> TrialOutput:
    """E4: CPU and peak memory of the core process with N agents.

    E4 runs the core and the agents in two processes; the agents of E4
    are not seeded (the resource metrics do not depend on their noise).
    POSIX only, as in Paper 1 (run it on Linux or inside WSL2).
    """
    _check_method(method)
    from experiments import run_e4

    previous = os.environ.get("MDT_E5_DURATION")
    os.environ["MDT_E5_DURATION"] = str(float(params["duration_s"]))
    try:
        r = run_e4.trial(int(params["n_agents"]))
    finally:
        if previous is None:
            os.environ.pop("MDT_E5_DURATION", None)
        else:
            os.environ["MDT_E5_DURATION"] = previous
    metrics = {
        "cpu_pct": float(r["cpu_pct"]),
        "peak_rss_mib": float(r["peak_rss_mib"]),
        "frames": float(r["frames"]),
        "overruns": float(r["overruns"]),
    }
    return TrialOutput(metrics=metrics, notes={"seeded_agents": False})
