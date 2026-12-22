"""Link check: the emulated links do what their record says (package P1).

Trial function for the experiment runner (``mission_dt.bench``). It runs
the core with N seeded virtual agents whose links and faults follow the
specification (``[parameters.link]`` and ``[[parameters.faults]]``, ADR
0006), and compares, message by message, what arrived with the link
record: the telemetry a listener received with the delivered rows of the
up links, and the commands each agent applied with the delivered rows of
its down link. It also measures how late the delivery thread hands
messages over against their planned delay.

The trial writes the link record as ``links.csv`` beside its record.
Needs a Mosquitto broker on 127.0.0.1:1883, as X0.
"""

from __future__ import annotations

import json
import threading
import time
from collections.abc import Mapping, Sequence
from typing import Any

import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion

from mission_dt.agents import BASE_LAT, BASE_LON, VirtualAgent, derive_seed
from mission_dt.bench.records import TrialOutput
from mission_dt.bench.stats import rank_percentile
from mission_dt.core import MissionDT
from mission_dt.link import (
    DOWN,
    UP,
    VehicleLink,
    parse_link_config,
    records_csv,
)

METHOD_CORE = "core"
SETTLE_S = 1.0  # registration settle, as in the Paper 1 scripts
TAIL_S = 2.0  # agents run this much longer than the core, as in E3


def _p(values: Sequence[float], q: float) -> float:
    return rank_percentile(values, q) if values else 0.0


class _Listener:
    """Records the telemetry the broker relays: (vehicle, seq, latency)."""

    def __init__(self, prefix: str) -> None:
        self.prefix = prefix
        self.seen: dict[str, set[int]] = {}
        self.latency_ms: list[float] = []
        self._lock = threading.Lock()
        self.cli = mqtt.Client(
            CallbackAPIVersion.VERSION2,
            client_id=f"{prefix}-listener",
            protocol=mqtt.MQTTv5,
        )
        self.cli.on_message = self._on_message
        self.cli.connect("127.0.0.1", 1883)
        self.cli.subscribe("missiondt/agents/+/telemetry", qos=0)
        self.cli.loop_start()

    def _on_message(
        self, cli: mqtt.Client, userdata: object, msg: mqtt.MQTTMessage
    ) -> None:
        now = time.time()
        vehicle = msg.topic.split("/")[2]
        if not vehicle.startswith(self.prefix):
            return
        payload = json.loads(msg.payload)
        with self._lock:
            self.seen.setdefault(vehicle, set()).add(int(payload["seq"]))
            self.latency_ms.append((now - float(payload["t_pub"])) * 1e3)

    def stop(self) -> None:
        self.cli.loop_stop()
        self.cli.disconnect()


def _delivered(rows: Sequence[Sequence[Any]], direction: str) -> set[int]:
    return {int(r[2]) for r in rows if r[1] == direction and r[5] == 1}


def link_check(
    params: Mapping[str, Any], method: str, seed: int
) -> TrialOutput:
    """One trial of the link check with N agents (see the module)."""
    if method != METHOD_CORE:
        raise ValueError(f"the link check has one method, {METHOD_CORE!r}")
    n_agents = int(params["n_agents"])
    duration = float(params["duration_s"])
    config = parse_link_config(params)
    prefix = "lc"
    listener = _Listener(prefix)
    core = MissionDT()
    agents: list[VirtualAgent] = []
    links: dict[str, VehicleLink] = {}
    goals = {}
    for i in range(n_agents):
        aid = f"{prefix}{i:02d}"
        link = config.for_vehicle(i, aid, seed)
        if link is not None:
            links[aid] = link
        dom = "aerial" if i % 2 else "surface"
        agents.append(
            VirtualAgent(
                aid,
                domain=dom,
                duration_s=duration + TAIL_S,
                seed=derive_seed(seed, i),
                link=link,
            )
        )
        goals[aid] = (
            BASE_LAT + 0.001 * (i % 5 - 2),
            BASE_LON + 0.001 * (i // 5),
            10.0 if dom == "aerial" else 0.0,
        )
    time.sleep(SETTLE_S)
    t0 = time.time()
    for link in links.values():
        link.start(t0)
    for agent in agents:
        agent.start()
    core.run(duration, goals=goals)
    for agent in agents:
        agent.join(timeout=duration + 30.0)
    time.sleep(0.3)  # the last telemetry reaches the listener
    listener.stop()

    rows = [row for link in links.values() for row in link.rows()]
    mismatch = 0
    for agent in agents:
        link = links.get(agent.aid)
        if link is None:
            continue
        own = link.rows()
        seen_up = listener.seen.get(agent.aid, set())
        mismatch += len(_delivered(own, UP) ^ seen_up)
        applied = {s for s in agent.act_seqs if isinstance(s, int)}
        mismatch += len(_delivered(own, DOWN) ^ applied)
    lateness = [
        (float(r[9]) - float(r[3])) * 1e3 - float(r[8])
        for r in rows
        if r[5] == 1 and float(r[8]) > 0.0 and r[9] != ""
    ]
    up_rows = [r for r in rows if r[1] == UP]
    down_rows = [r for r in rows if r[1] == DOWN]
    act_lat = [x * 1e3 for a in agents for x in a.act_latencies]
    metrics = {
        "record_mismatch": float(mismatch),
        "link_errors": float(sum(link.errors for link in links.values())),
        "overruns": float(core.frame_overruns),
        "up_loss_obs": _loss(up_rows),
        "down_loss_obs": _loss(down_rows),
        "up_lat_p50_ms": _p(listener.latency_ms, 50),
        "up_lat_p99_ms": _p(listener.latency_ms, 99),
        "down_lat_p50_ms": _p(act_lat, 50),
        "down_lat_p99_ms": _p(act_lat, 99),
        "lateness_p50_ms": _p(lateness, 50),
        "lateness_p99_ms": _p(lateness, 99),
    }
    return TrialOutput(
        metrics=metrics,
        notes={"links": len(links), "messages": len(rows)},
        files={"links.csv": records_csv(rows)},
    )


def _loss(rows: Sequence[Sequence[Any]]) -> float:
    return sum(1 for r in rows if r[5] == 0) / len(rows) if rows else 0.0
