"""
E2 of the paper -- Swarm-reaction latency.

Scenario: N agents start on a circle (radius R_M) and receive antipodal
goals, forcing everyone through the center and creating repeated
separation conflicts. The mission core runs with swarm=True: the
collective features phi (inter-agent distances) trigger a separation rule
that replaces lambda for conflicting neighbors.

Measured, per corrective actuation delivered to a neighbor:
    propagation latency = t_apply(neighbor) - t_pub(triggering telemetry)
i.e., the full path: maneuvering agent publishes telemetry -> mission
core frame (f_d + Phi + separation) -> corrective actuation received
by the neighbor. Upper bound by design: ~2 frames (250 ms) + delivery.

Also reports Gamma frame cost with the O(N^2) phi computation on, to
show the twin still meets the 125 ms deadline with the separation rule active.

    python experiments/run_e2.py [--publish-all] [N ...]   # default N: 10 25 50
Agents publish at 8.33 Hz (one of every six 50 Hz samples) and the script
writes e2_swarm.json; with --publish-all they publish every 50 Hz sample and
the script writes e2_swarm_50hz.json.
"""

import json
import math
import os
import statistics as st
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mission_dt.agents import (
    BASE_LAT,
    BASE_LON,
    RESULT_RATE_FIELD,
    VirtualAgent,
    derive_seed,
    publish_all_requested,
)
from mission_dt.core import MissionDT

RES = os.environ.get("MDT_RESULTS") or str(
    Path(__file__).resolve().parent.parent / "results"
)
os.makedirs(RES, exist_ok=True)


def pctl(v, p):
    s = sorted(v)
    return s[min(len(s) - 1, int(p / 100.0 * len(s)))] if s else None


def run_e2(
    n_agents: int,
    duration: float = 40.0,
    radius_m: float = 40.0,
    sep_m: float = 12.0,
    decimate: bool = True,
    seed: int | None = None,
) -> dict[str, Any]:
    """E2 trial; seed makes the agents reproducible (None: unseeded)."""
    dt = MissionDT(swarm=True, sep_m=sep_m)
    agents, goals = [], {}
    for i in range(n_agents):
        th = 2 * math.pi * i / n_agents
        dlat = radius_m * math.cos(th) / 111_320.0
        dlon = (
            radius_m
            * math.sin(th)
            / (111_320.0 * math.cos(math.radians(BASE_LAT)))
        )
        dom = "aerial" if i % 2 else "surface"
        a = VirtualAgent(
            f"sw{i:03d}",
            seed=derive_seed(seed, i),
            domain=dom,
            duration_s=duration + 2,
            decimate=decimate,
        )
        a.lat, a.lon = BASE_LAT + dlat, BASE_LON + dlon
        a.yaw = th + math.pi  # facing the center
        agents.append(a)
        goals[a.aid] = (
            BASE_LAT - dlat,
            BASE_LON - dlon,  # antipode
            15.0 if dom == "aerial" else 0.0,
        )
    time.sleep(1.0)
    for a in agents:
        a.start()
    dt.run(duration, goals=goals)
    for a in agents:
        a.join(timeout=5)
    lat_sw = [x for a in agents for x in a.swarm_latencies]
    return {
        "n_agents": n_agents,
        "duration_s": duration,
        "sep_m": sep_m,
        RESULT_RATE_FIELD: decimate,
        "frames": dt.frames,
        "overruns": dt.frame_overruns,
        "avoid_events": dt.avoid_events,
        "frame_ms": {
            "mean": st.mean(dt.frame_compute) * 1e3,
            "std": st.pstdev(dt.frame_compute) * 1e3,
            "p99": pctl(dt.frame_compute, 99) * 1e3,
            "max": max(dt.frame_compute) * 1e3,
        },
        "swarm_lat_ms": {
            "mean": st.mean(lat_sw) * 1e3,
            "std": st.pstdev(lat_sw) * 1e3,
            "p50": pctl(lat_sw, 50) * 1e3,
            "p95": pctl(lat_sw, 95) * 1e3,
            "p99": pctl(lat_sw, 99) * 1e3,
            "max": max(lat_sw) * 1e3,
            "n": len(lat_sw),
        },
        "release_jitter_ms": {
            "mean": st.mean(dt.release_jitter) * 1e3,
            "std": st.pstdev(dt.release_jitter) * 1e3,
            "p99": pctl(dt.release_jitter, 99) * 1e3,
            "max": max(dt.release_jitter) * 1e3,
        },
        "core_cpu_pct": 100.0 * (dt.cpu_loop_s + dt.cpu_net_s) / duration,
        "raw_swarm_lat_ms": [x * 1e3 for x in lat_sw],
        "raw_release_jitter_ms": [x * 1e3 for x in dt.release_jitter],
        "raw_frame_compute_ms": [x * 1e3 for x in dt.frame_compute],
    }


if __name__ == "__main__":
    # --publish-all: agents publish every 50 Hz sample (E2 at 50 Hz),
    # results in e2_swarm_50hz.json
    dec = not publish_all_requested(sys.argv[1:])
    sizes = [int(x) for x in sys.argv[1:] if not x.startswith("--")] or [
        10,
        25,
        50,
    ]
    name = "e2_swarm.json" if dec else "e2_swarm_50hz.json"
    fn = f"{RES}/{name}"
    out = json.load(open(fn)) if os.path.exists(fn) else []
    out = [r for r in out if r["n_agents"] not in sizes]
    for n in sizes:
        print(
            f"[E2] N={n} publication {'8.33' if dec else '50'} Hz ...",
            flush=True,
        )
        r = run_e2(n, decimate=dec)
        out.append(r)
        json.dump(out, open(fn, "w"))
        s = r["swarm_lat_ms"]
        print(
            f"     events={s['n']} lat p50={s['p50']:.0f}ms p95={s['p95']:.0f}ms "
            f"p99={s['p99']:.0f}ms max={s['max']:.0f}ms | "
            f"frame_p99={r['frame_ms']['p99']:.2f}ms overruns={r['overruns']}",
            flush=True,
        )
        time.sleep(2)
    print("done")
