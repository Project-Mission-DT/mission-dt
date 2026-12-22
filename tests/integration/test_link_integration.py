"""Emulated links with the core, the agents and a broker (ADR 0006)."""

from __future__ import annotations

import csv
import io
import json
import threading
import time
from pathlib import Path

import paho.mqtt.client as mqtt
import pytest

from mission_dt.agents import VirtualAgent, derive_seed
from mission_dt.bench import runner
from mission_dt.bench.records import read_records
from mission_dt.bench.spec import load_spec
from mission_dt.link import parse_link_config

pytestmark = pytest.mark.usefixtures("broker")

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "experiments" / "specs" / "link-check.toml"


class Listener:
    """Collects the telemetry payloads of one vehicle."""

    def __init__(self, aid: str) -> None:
        self.payloads: list[dict] = []
        self._lock = threading.Lock()
        self.cli = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id=f"it-{aid}-listen"
        )
        self.cli.on_message = self._on_message
        self.cli.connect("127.0.0.1", 1883)
        self.cli.subscribe(f"missiondt/agents/{aid}/telemetry", qos=0)
        self.cli.loop_start()
        time.sleep(0.2)

    def _on_message(
        self, cli: mqtt.Client, userdata: object, msg: mqtt.MQTTMessage
    ) -> None:
        with self._lock:
            self.payloads.append(json.loads(msg.payload))

    def stop(self) -> None:
        time.sleep(0.3)
        self.cli.loop_stop()
        self.cli.disconnect()


def run_agent(aid: str, params: dict, seed: int, duration: float) -> tuple:
    config = parse_link_config(params)
    link = config.for_vehicle(0, aid, seed)
    assert link is not None
    listener = Listener(aid)
    agent = VirtualAgent(
        aid, duration_s=duration, seed=derive_seed(seed, 0), link=link
    )
    link.start()
    agent.start()
    agent.join(timeout=duration + 10)
    listener.stop()
    return link, listener


def test_link_check_quick_run_matches_its_record(tmp_path: Path) -> None:
    spec = load_spec(SPEC, quick=True)
    run_dir = runner.run(spec, tmp_path / "run", progress=None)
    (record,) = read_records(run_dir / runner.TRIALS)
    assert record.status == "ok", record.error
    assert record.metrics["record_mismatch"] == 0.0
    assert record.metrics["link_errors"] == 0.0
    assert record.metrics["lateness_p50_ms"] <= 5.0
    text = (run_dir / runner.RAW_DIR / "00001-links.csv").read_text("utf-8")
    rows = list(csv.DictReader(io.StringIO(text)))
    causes = {r["cause"] for r in rows}
    faults = {r["fault"] for r in rows}
    assert {"delivered", "loss", "outage", "partition", "silent"} <= causes
    assert {"late", "frozen", "silent"} <= faults


def test_telemetry_arrives_exactly_as_recorded() -> None:
    params = {
        "link": {
            "up": {
                "loss": "bernoulli",
                "p": 0.3,
                "delay_ms": 30.0,
                "jitter_ms": 20.0,
            }
        }
    }
    link, listener = run_agent("itlk", params, seed=4, duration=2.0)
    delivered = {r[2] for r in link.rows() if r[5] == 1}
    seen = {p["seq"] for p in listener.payloads}
    assert seen == delivered
    assert 0 < len(delivered) < len(link.rows())


def test_same_seed_same_fates_whatever_the_timing() -> None:
    params = {"link": {"up": {"loss": "bernoulli", "p": 0.4}}}
    first, _ = run_agent("itsa", params, seed=8, duration=1.5)
    second, _ = run_agent("itsa", params, seed=8, duration=1.5)
    a = {r[2]: r[6] for r in first.rows()}
    b = {r[2]: r[6] for r in second.rows()}
    common = set(a) & set(b)
    assert len(common) >= 5
    assert all(a[i] == b[i] for i in common)


def test_a_frozen_vehicle_repeats_its_state() -> None:
    params = {"faults": [{"vehicle": 0, "kind": "frozen", "start_s": 0.6}]}
    link, listener = run_agent("itfz", params, seed=2, duration=2.0)
    frozen = {r[2] for r in link.rows() if r[7] == "frozen"}
    held = [p for p in listener.payloads if p["seq"] in frozen]
    assert len(held) >= 3
    assert all(p["gps"] == held[0]["gps"] for p in held)
    assert len({p["seq"] for p in held}) == len(held)
    assert len({p["t_pub"] for p in held}) == len(held)
