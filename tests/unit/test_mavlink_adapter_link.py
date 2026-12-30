"""The adapter's link hooks and command age, with fake MAVLink and MQTT."""

from __future__ import annotations

import json
import time
from types import SimpleNamespace
from typing import Any

import pytest

pytest.importorskip("pymavlink")

from mission_dt import mavlink_adapter as ma
from mission_dt.link import parse_link_config


class FakeMav:
    """Stands for the MAVLink connection and records the commands."""

    target_system = 1
    target_component = 1

    def __init__(self) -> None:
        self.mav = self
        self.commands: list[tuple[Any, ...]] = []

    def set_attitude_target_send(self, *args: Any) -> None:
        self.commands.append(args)


class FakeClient:
    """Stands for the MQTT client and records the publications."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self.on_message = None
        self.published: list[tuple[str, Any]] = []

    def connect(self, *args: Any) -> None:
        pass

    def socket(self) -> SimpleNamespace:
        return SimpleNamespace(setsockopt=lambda *a: None)

    def subscribe(self, *args: Any, **kwargs: Any) -> None:
        pass

    def loop_start(self) -> None:
        pass

    def publish(self, topic: str, payload: Any, **kwargs: Any) -> None:
        self.published.append((topic, payload))


@pytest.fixture
def adapter_factory(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(
        ma.mavutil, "mavlink_connection", lambda *a, **k: FakeMav()
    )
    monkeypatch.setattr(ma.mqtt, "Client", FakeClient)

    def make(**kwargs: Any) -> ma.MavlinkAdapter:
        return ma.MavlinkAdapter("boat1", "tcp:fake:0", **kwargs)

    return make


def command(age_s: float, seq: int = 1) -> SimpleNamespace:
    payload = {
        "tau": 0.5,
        "alpha": 0.1,
        "t_pub": time.time() - age_s,
        "seq": seq,
    }
    return SimpleNamespace(payload=json.dumps(payload).encode())


def position() -> SimpleNamespace:
    return SimpleNamespace(
        lat=-300577000,
        lon=-511729000,
        relative_alt=0,
        vx=100,
        vy=0,
        vz=0,
        hdg=9000,
        time_boot_ms=1000,
    )


def test_commands_older_than_the_limit_are_discarded(adapter_factory) -> None:
    ad = adapter_factory()
    assert ad.max_cmd_age_s == pytest.approx(ma.T_F)
    ad._on_act(None, None, command(age_s=0.2))
    assert (ad.cmd_discarded, ad.cmd_sent) == (1, 0)
    patient = adapter_factory(max_cmd_age_s=0.5)
    patient._on_act(None, None, command(age_s=0.2))
    assert (patient.cmd_discarded, patient.cmd_sent) == (0, 1)
    assert patient.act_seqs == [1]


def test_a_lossy_down_link_holds_the_command_back(adapter_factory) -> None:
    config = parse_link_config(
        {"link": {"down": {"loss": "bernoulli", "p": 1.0}}}
    )
    link = config.for_vehicle(0, "boat1", seed=1)
    ad = adapter_factory(link=link)
    ad._on_act(None, None, command(age_s=0.0, seq=1))
    assert ad.cmd_sent == 0
    assert ad.mav.commands == []
    assert link.rows()[0][6] == "loss"


def test_telemetry_passes_the_up_link_and_a_frozen_fault_holds_it(
    adapter_factory,
) -> None:
    config = parse_link_config(
        {"faults": [{"vehicle": 0, "kind": "frozen", "start_s": 0.0}]}
    )
    link = config.for_vehicle(0, "boat1", seed=1)
    ad = adapter_factory(link=link)
    link.start()
    first = position()
    ad._publish(first, time.time())
    moved = position()
    moved.lat += 1000
    ad._publish(moved, time.time())
    assert ad.msgs_out == 2
    bodies = [json.loads(p) for _, p in ad.cli.published]
    assert bodies[0]["gps"] == bodies[1]["gps"]
    assert [b["seq"] for b in bodies] == [1, 2]
    link.close()


class FakeRecorder:
    """Keeps what the adapter gives to the record."""

    def __init__(self) -> None:
        self.bodies: list[dict[str, Any]] = []
        self.states: list[Any] = []

    def telemetry(self, vehicle: str, body: dict[str, Any]) -> None:
        self.bodies.append(body)

    def truth(self, vehicle: str, state: Any) -> None:
        self.states.append(state)


def test_boot_clock_keeps_the_shortest_delay_and_sees_a_restart() -> None:
    clock = ma.BootClock()
    assert clock.unix(1000, 101.05) == pytest.approx(101.05)
    assert clock.unix(2000, 102.01) == pytest.approx(102.01)
    assert clock.unix(3000, 103.50) == pytest.approx(103.01)
    assert clock.unix(10, 200.0) == pytest.approx(200.0)


def test_record_gets_the_telemetry_before_the_faults(adapter_factory) -> None:
    config = parse_link_config(
        {"faults": [{"vehicle": 0, "kind": "frozen", "start_s": 0.0}]}
    )
    recorder = FakeRecorder()
    ad = adapter_factory(
        link=config.for_vehicle(0, "boat1", seed=1), recorder=recorder
    )
    ad.link.start()
    for i in range(2):
        msg = position()
        msg.lat += 1000 * i
        msg.time_boot_ms += 120 * i
        ad._publish(msg, time.time() + 0.12 * i)
    sent = [json.loads(p) for _, p in ad.cli.published]
    assert recorder.bodies[0]["gps"] != recorder.bodies[1]["gps"]
    assert sent[0]["gps"] == sent[1]["gps"]
    assert sent[0]["t_meas"] == sent[1]["t_meas"]
    assert recorder.bodies[1]["t_meas"] > recorder.bodies[0]["t_meas"]
    ad.link.close()


def test_true_state_of_a_simulated_autopilot(adapter_factory) -> None:
    recorder = FakeRecorder()
    ad = adapter_factory(recorder=recorder)
    msg = SimpleNamespace(
        lat_int=-300577001,
        lon_int=-511729002,
        alt=35.0,
        roll=0.1,
        pitch=-0.2,
        yaw=0.5,
        vn=1.0,
        ve=2.0,
        vd=-0.5,
    )
    ad._record_truth(msg, 10.0)
    assert recorder.states == []  # the height of the start is not known yet
    ad.home_alt = 20.0
    ad._record_truth(msg, 11.0)
    (state,) = recorder.states
    assert (state.t, state.lat, state.lon) == (11.0, -30.0577001, -51.1729002)
    assert (state.alt, state.v_north, state.v_east) == (15.0, 1.0, 2.0)
    assert state.v_up == 0.5
    assert (state.roll, state.pitch) == (0.1, -0.2)
    msg.lat_int = msg.lon_int = 0
    ad._record_truth(msg, 12.0)
    assert (len(recorder.states), ad.truth_rejected) == (1, 1)
