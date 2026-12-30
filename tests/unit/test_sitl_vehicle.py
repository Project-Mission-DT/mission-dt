"""The vehicle that follows a route, with fake MAVLink and MQTT."""

from __future__ import annotations

import json
import math
import time
from types import SimpleNamespace
from typing import Any

import pytest

pytest.importorskip("pymavlink")

from mission_dt import mavlink_adapter as ma
from mission_dt.mission.geometry import LocalFrame
from mission_dt.model import M_PER_DEG
from mission_dt.sitl import vehicle as vh
from mission_dt.sitl.environment import Area, Environment
from mission_dt.sitl.flight import FlightError, with_duration
from mission_dt.sitl.plan import Route, TimedTrack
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
        self.parameters: list[tuple[str, float]] = []

    def param_set_send(
        self, _s: int, _c: int, name: bytes, value: float, _k: int
    ) -> None:
        self.parameters.append((name.decode(), value))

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
    vehicle.follow(10.5)
    send(vehicle, position(-30.0), 11.0)
    assert vehicle.mav.targets[-1][5] == round(NORTH_20 * 1e7)
    send(vehicle, position(-30.0), 12.0)
    assert len(vehicle.mav.targets) == 1  # not repeated so soon
    send(vehicle, position(-30.0), 17.0)
    assert len(vehicle.mav.targets) == 2  # in case the first one was lost
    send(vehicle, position(NORTH_20), 18.0)
    assert vehicle.points_reached == 1
    assert vehicle.mav.targets[-1][5] == -300000000


def track_of(altitude: float) -> TimedTrack:
    """Ten seconds to the east at 1 m/s, with a battery that falls."""
    return TimedTrack(
        ((0.0, 0.0, 0.0, altitude), (10.0, 10.0, 0.0, altitude)),
        (-30.0, -51.0),
        {"battery": ((0.0, 16.0), (10.0, 15.0))},
    )


def test_quadcopter_gets_the_place_and_the_velocity(make: Any) -> None:
    quad = make("aerial", 20.0)
    quad.route = track_of(20.0)
    quad.follow(100.0)
    send(quad, position(-30.0), 105.0)
    target = quad.mav.targets[-1]
    assert target[4] == vh.POSITION_AND_VELOCITY
    assert target[7] == 20.0
    assert target[8:11] == pytest.approx((0.0, 1.0, 0.0))
    send(quad, position(-30.0), 105.1)
    assert len(quad.mav.targets) == 1  # not so soon


def test_boat_is_pulled_towards_its_place(make: Any) -> None:
    boat = make("surface", 0.0)
    boat.route = track_of(0.0)
    boat.follow(100.0)
    send(boat, position(-30.0), 101.0)  # 1 m behind
    north, east, _ = boat.mav.targets[-1][8:11]
    assert boat.mav.targets[-1][4] == vh.VELOCITY_ONLY
    assert north == pytest.approx(0.0, abs=1e-6)
    assert east == pytest.approx(1.0 + vh.PULL_PER_S, rel=1e-3)
    send(boat, position(NORTH_20), 102.0)  # far away: at most this fast
    north, east, _ = boat.mav.targets[-1][8:11]
    assert math.hypot(north, east) == pytest.approx(vh.BOAT_SPEED_MPS)


def test_battery_of_the_track_is_reported_and_true(make: Any) -> None:
    quad = make("aerial", 20.0)
    quad.route = track_of(20.0)
    quad.follow(100.0)
    send(quad, position(-30.0), 104.0)
    assert quad.vb == pytest.approx(15.6)
    assert quad._true_signals(104.0) == {"battery": pytest.approx(15.6)}
    assert make("aerial", 20.0)._true_signals(1.0) == {}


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


LAKE = Area("lake", "water", ((-50, 10), (50, 10), (50, 99), (-50, 99)))


def true_state(north_m: float) -> Any:
    lat = -30.0 + north_m / M_PER_DEG
    return SimpleNamespace(
        get_type=lambda: "SIM_STATE",
        lat_int=round(lat * 1e7),
        lon_int=-510000000,
    )


def windy(make: Any, domain: str) -> RouteVehicle:
    vehicle = make(domain, 0.0 if domain == "surface" else 20.0)
    vehicle.environment = Environment(
        (LAKE,), {"land": 2.0, "water": 5.0}, 90.0, leeway=0.04
    )
    vehicle._frame = LocalFrame(-30.0, -51.0)
    return vehicle


def test_wind_of_the_simulator_follows_the_place(make) -> None:
    vehicle = windy(make, "aerial")
    vehicle._handle(true_state(0.0), 100.0)
    assert dict(vehicle.mav.parameters) == {
        "SIM_WIND_DIR": 90.0,
        "SIM_WIND_SPD": 2.0,
    }
    vehicle.mav.parameters.clear()
    vehicle._handle(true_state(20.0), 100.1)  # too soon to look again
    assert vehicle.mav.parameters == []
    vehicle._handle(true_state(20.0), 100.5)
    assert vehicle.mav.parameters == [("SIM_WIND_SPD", 5.0)]
    vehicle.mav.parameters.clear()
    vehicle._handle(true_state(21.0), 101.0)  # nothing changed
    assert vehicle.mav.parameters == []
    vehicle._handle(true_state(22.0), 111.0)  # told again after a while
    assert len(vehicle.mav.parameters) == 2


def test_boat_gets_the_push_of_the_wind_as_a_current(make) -> None:
    vehicle = windy(make, "surface")
    vehicle._handle(true_state(20.0), 100.0)
    sent = dict(vehicle.mav.parameters)
    assert sent == {"SIM_TIDE_DIR": 90.0, "SIM_TIDE_SPEED": 0.2}
