"""The AsyncAPI description must match what the code sends."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest
import yaml

from mission_dt import model as md
from mission_dt.agents import VirtualAgent

ROOT = Path(__file__).resolve().parents[2]
ASYNCAPI = ROOT / "doc" / "asyncapi" / "mission-dt-mqtt.yaml"
SOURCES = [
    ROOT / "mission_dt" / "agents.py",
    ROOT / "mission_dt" / "core.py",
    ROOT / "mission_dt" / "mavlink_adapter.py",
]


@pytest.fixture(scope="module")
def doc() -> dict[str, Any]:
    with ASYNCAPI.open(encoding="utf-8") as f:
        data: dict[str, Any] = yaml.safe_load(f)
    return data


def payload(doc: dict[str, Any], name: str) -> dict[str, Any]:
    msg: dict[str, Any] = doc["components"]["messages"][name]["payload"]
    return msg


def test_version_and_channels(doc: dict[str, Any]) -> None:
    assert doc["asyncapi"] == "3.0.0"
    addresses = {c["address"] for c in doc["channels"].values()}
    assert addresses == {
        "missiondt/agents/{agentId}/telemetry",
        "missiondt/agents/{agentId}/actuation",
        "missiondt/agents/{agentId}/register",
    }


def test_every_topic_in_the_code_is_described(doc: dict[str, Any]) -> None:
    described = {c["address"].split("/")[-1] for c in doc["channels"].values()}
    used = set()
    for src in SOURCES:
        text = src.read_text(encoding="utf-8")
        used |= set(re.findall(r"missiondt/agents/[^\"']*?/(\w+)", text))
    assert used
    assert used <= described


def test_telemetry_fields_match_the_virtual_agent(doc: dict[str, Any]) -> None:
    agent = VirtualAgent.__new__(VirtualAgent)
    agent._init_state("ag000", "aerial", 6, 1.0, True, 0.0, 1)
    sent = agent._telemetry()
    schema = payload(doc, "Telemetry")
    assert set(sent) == set(schema["required"])
    assert set(sent) == set(schema["properties"])
    for key in ("gps", "att", "vel", "imu", "mag", "baro"):
        assert len(sent[key]) == schema["properties"][key]["minItems"]
    assert md.Msg.from_payload(sent).seq == sent["seq"]


def test_actuation_fields_match_the_command_functions(
    doc: dict[str, Any],
) -> None:
    schema = payload(doc, "Actuation")
    params = md.Params()
    state = md.State(p=(-30.0, -51.0, 5.0))
    for domain in (md.AERIAL, md.SURFACE):
        cmd = md.lam(domain, state, (-30.001, -51.0, 10.0), params)
        keys = set(cmd) | {"t_pub", "seq"}  # added by the core
        assert keys <= set(schema["properties"])
        assert set(schema["required"]) <= keys
        assert 0.0 <= cmd["tau"] <= schema["properties"]["tau"]["maximum"]
    for extra in ("avoid", "trig_t", "trig_id"):
        assert extra in schema["properties"]


def test_actuation_sequence_number(doc: dict[str, Any]) -> None:
    """Commands carry a per-vehicle sequence number from 1 (ADR 0006)."""
    schema = payload(doc, "Actuation")
    assert "seq" in schema["required"]
    assert schema["properties"]["seq"]["type"] == "integer"
    assert schema["properties"]["seq"]["minimum"] == 1


def test_register_payload(doc: dict[str, Any]) -> None:
    schema = payload(doc, "Register")
    assert set(schema["required"]) == {"domain", "kind"}
    assert schema["properties"]["domain"]["enum"] == [md.AERIAL, md.SURFACE]
    assert schema["properties"]["kind"]["enum"] == ["virtual", "physical"]


def test_qos_and_retain(doc: dict[str, Any]) -> None:
    ops = doc["operations"]
    assert ops["sendTelemetry"]["bindings"]["mqtt"]["qos"] == 0
    assert ops["sendActuation"]["bindings"]["mqtt"]["qos"] == 0
    reg = ops["sendRegister"]["bindings"]["mqtt"]
    assert (reg["qos"], reg["retain"]) == (1, True)
