"""The vehicle that follows a route, with fake MAVLink and MQTT."""

from __future__ import annotations

import json
import time
from types import SimpleNamespace
from typing import Any

import pytest

pytest.importorskip("pymavlink")

from mission_dt import mavlink_adapter as ma
from mission_dt.model import M_PER_DEG
from mission_dt.sitl.flight import FlightError, with_duration
from mission_dt.sitl.plan import Route
from mission_dt.sitl.vehicle import RouteVehicle

NORTH_20 = -30.0 + 20 / M_PER_DEG


class FakeMav:
    """Stands for the MAVLink connection and records what is sent."""

    target_system = 1
    target_component = 1

    def __init__(self) -> None:
        self.mav = self
        self.targets: list[tuple[Any, ...]] = []
        self.commands: list[int] = []
        self.attitudes = 0

    def set_position_target_global_int_send(self, *args: Any) -> None:
        self.targets.append(args)

    def set_attitude_target_send(self, *args: Any) -> None:
        self.attitudes += 1

    def command_long_send(self, *args: Any) -> None:
        self.commands.append(args[2])

    def set_mode(self, mode: str) -> None:
        self.mode = mode

    def arducopter_arm(self) -> None:
        self.armed = True


@pytest.fixture
def make(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(
        ma.mavutil, "mavlink_connection", lambda *a, **k: FakeMav()
    )
    monkeypatch.setattr(
        ma.mqtt,
        "Client",
        lambda *a, **k: SimpleNamespace(
            connect=lambda *a: None,
            socket=lambda: SimpleNamespace(setsockopt=lambda *a: None),
            subscribe=lambda *a, **k: None,
            loop_start=lambda: None,
            publish=lambda *a, **k: None,
        ),
    )

    def build(domain: str, altitude: float) -> RouteVehicle:
        route = Route(((-30.0, -51.0), (NORTH_20, -51.0)), altitude)
        return RouteVehicle("v", "tcp:fake:0", route, domain)

    return build


def position(lat: float, alt_m: float = 0.0, boot_ms: int = 1000) -> Any:
    return SimpleNamespace(
        get_type=lambda: "GLOBAL_POSITION_INT",
        lat=round(lat * 1e7),
        lon=-510000000,
        alt=round(alt_m * 1e3),
        relative_alt=round(alt_m * 1e3),
        hdg=0,
        vx=0,
        vy=0,
        vz=0,
        time_boot_ms=boot_ms,
    )


def send(vehicle: RouteVehicle, message: Any, t: float) -> None:
    for _ in range(ma.DECIM):  # one of six positions is published
        vehicle._handle(message, t)


def test_route_goes_from_point_to_point_and_repeats(make: Any) -> None:
    vehicle = make("surface", 0.0)
    send(vehicle, position(-30.0), 10.0)
    assert vehicle.mav.targets == []  # the mission did not start yet
    vehicle.follow()
    send(vehicle, position(-30.0), 11.0)
    assert vehicle.mav.targets[-1][5] == round(NORTH_20 * 1e7)
    send(vehicle, position(-30.0), 12.0)
    assert len(vehicle.mav.targets) == 1  # not repeated so soon
    send(vehicle, position(-30.0), 17.0)
    assert len(vehicle.mav.targets) == 2  # in case the first one was lost
    send(vehicle, position(NORTH_20), 18.0)
    assert vehicle.points_reached == 1
    assert vehicle.mav.targets[-1][5] == -300000000


def test_commands_of_the_core_do_not_move_the_vehicle(make: Any) -> None:
    vehicle = make("surface", 0.0)
    body = {"tau": 1.0, "alpha": 0.0, "t_pub": time.time(), "seq": 1}
    vehicle._on_act(None, None, SimpleNamespace(payload=json.dumps(body)))
    vehicle._send_cmd(1.0, 0.0)
    assert len(vehicle.act_latencies) == 1
    assert vehicle.mav.attitudes == 0


def test_take_off_is_repeated_until_it_leaves_the_ground(make: Any) -> None:
    quad = make("aerial", 20.0)
    assert not quad.at_altitude()
    assert not quad.at_altitude()
    assert quad.mav.commands == [ma.MAV.MAV_CMD_NAV_TAKEOFF] * 2
    quad._handle(position(-30.0, alt_m=5.0), 1.0)
    assert not quad.at_altitude()
    assert len(quad.mav.commands) == 2
    quad._handle(position(-30.0, alt_m=19.5), 2.0)
    assert quad.at_altitude()
    assert make("surface", 0.0).at_altitude()


def test_samples_pair_arrival_and_simulated_time(make: Any) -> None:
    vehicle = make("surface", 0.0)
    vehicle._handle(position(-30.0, boot_ms=2500), 7.0)
    assert vehicle.samples == [(7.0, 2.5)]


def test_duration_of_the_mission_file() -> None:
    text = "[mission]\nduration_s = 300\nx = 1\n"
    assert with_duration(text, 60) == "[mission]\nduration_s = 60\nx = 1\n"
    with pytest.raises(FlightError):
        with_duration("[mission]\n", 60)
