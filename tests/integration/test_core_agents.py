"""The core and seeded virtual agents running together over MQTT."""

from __future__ import annotations

import json
import threading
import time

import paho.mqtt.client as mqtt
import pytest

from mission_dt.agents import BASE_LAT, BASE_LON, VirtualAgent, derive_seed
from mission_dt.core import MissionDT

pytestmark = pytest.mark.usefixtures("broker")

DURATION_S = 3.0


def start_agents(prefix: str, n: int, seed: int) -> list[VirtualAgent]:
    agents = [
        VirtualAgent(
            f"{prefix}{i:02d}",
            domain="aerial" if i % 2 else "surface",
            duration_s=DURATION_S + 2,
            seed=derive_seed(seed, i),
        )
        for i in range(n)
    ]
    time.sleep(1.0)  # registration settle, as in the experiments
    return agents


def test_core_steers_every_registered_agent() -> None:
    agents = start_agents("it", 3, seed=11)
    core = MissionDT()
    goals = {
        a.aid: (
            BASE_LAT + 0.001,
            BASE_LON,
            10.0 if a.domain == "aerial" else 0,
        )
        for a in agents
    }
    for a in agents:
        a.start()
    core.run(DURATION_S, goals=goals)
    for a in agents:
        a.join(timeout=10)

    expected_frames = DURATION_S / core.frame_s
    assert expected_frames - 3 <= core.frames <= expected_frames + 1
    assert core.frame_overruns == 0
    assert {a.aid for a in agents} <= set(core.dom)
    assert core.msg_latencies
    for a in agents:
        assert a.msgs_out > 0
        assert a.act_latencies, f"{a.aid} received no command"
        assert a.speed > 0.0, f"{a.aid} did not move"


def test_seeded_agents_start_identically() -> None:
    first = start_agents("sa", 2, seed=5)
    second = start_agents("sb", 2, seed=5)
    for a, b in zip(first, second, strict=True):
        assert (a.lat, a.lon, a.yaw) == (b.lat, b.lon, b.yaw)
    for a in (*first, *second):  # clear the retained registrations
        info = a.cli.publish(
            f"missiondt/agents/{a.aid}/register", b"", qos=1, retain=True
        )
        info.wait_for_publish(timeout=5)
        a.cli.loop_stop()
        a.cli.disconnect()


def test_actuation_carries_consecutive_sequence_numbers() -> None:
    """The commands to each vehicle are numbered 1, 2, 3, ... (ADR 0006)."""
    seen: dict[str, list[int]] = {}
    lock = threading.Lock()

    def on_message(
        cli: mqtt.Client, userdata: object, msg: mqtt.MQTTMessage
    ) -> None:
        aid = msg.topic.split("/")[2]
        seq = json.loads(msg.payload)["seq"]
        with lock:
            seen.setdefault(aid, []).append(seq)

    listener = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2, client_id="it-seq-listener"
    )
    listener.on_message = on_message
    listener.connect("127.0.0.1", 1883)
    listener.subscribe("missiondt/agents/+/actuation", qos=0)
    listener.loop_start()
    agents = start_agents("sq", 2, seed=7)
    core = MissionDT()
    goals = {
        a.aid: (
            BASE_LAT + 0.001,
            BASE_LON,
            10.0 if a.domain == "aerial" else 0,
        )
        for a in agents
    }
    for a in agents:
        a.start()
    core.run(DURATION_S, goals=goals)
    for a in agents:
        a.join(timeout=10)
    time.sleep(0.3)  # let the last commands reach the listener
    listener.loop_stop()
    listener.disconnect()
    for a in agents:
        seqs = seen.get(a.aid, [])
        assert seqs, f"no command to {a.aid}"
        assert seqs == list(range(1, len(seqs) + 1))
