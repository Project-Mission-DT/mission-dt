"""A small autopilot that stands for the ArduPilot simulators in tests.

It takes the command line of ``mission_dt.sitl.simulators.command`` and
answers MAVLink over TCP as far as the project needs: modes, arming,
take-off and position targets. The vehicle goes straight to its target at
constant speed. It is not a model of a real vehicle.
"""

from __future__ import annotations

import math
import os
import sys
import time

os.environ["MAVLINK20"] = "1"  # SIM_STATE has fields of MAVLink 2

from pymavlink import mavutil

MAV = mavutil.mavlink
M_PER_DEG = 111_320.0
RATE_HZ = 50
GUIDED = {"ardurover": 15, "arducopter": 4}
SPEED = {"ardurover": 2.0, "arducopter": 8.0}
CLIMB = 10.0


class Vehicle:
    """State of the vehicle and its answers."""

    def __init__(self, program: str, home: str) -> None:
        self.copter = program == "arducopter"
        lat, lon, _, heading = map(float, home.split(","))
        self.home, self.yaw = (lat, lon), math.radians(heading)
        self.east = self.north = self.alt = 0.0
        self.target = (0.0, 0.0, 0.0)
        self.mode, self.guided = 0, GUIDED[program]
        self.speed = SPEED[program]
        self.armed = False
        self.scale = M_PER_DEG * math.cos(math.radians(lat))

    def receive(self, m: object) -> None:
        kind = m.get_type()
        if kind == "SET_MODE":
            self.mode = m.custom_mode
        elif kind == "COMMAND_LONG":
            if m.command == MAV.MAV_CMD_DO_SET_MODE:
                self.mode = int(m.param2)
            elif m.command == MAV.MAV_CMD_COMPONENT_ARM_DISARM:
                self.armed = m.param1 > 0
            elif m.command == MAV.MAV_CMD_NAV_TAKEOFF and self.armed:
                self.target = (self.east, self.north, m.param7)
        elif kind == "SET_POSITION_TARGET_GLOBAL_INT":
            self.target = (
                (m.lon_int / 1e7 - self.home[1]) * self.scale,
                (m.lat_int / 1e7 - self.home[0]) * M_PER_DEG,
                m.alt,
            )

    def step(self, dt: float) -> None:
        de, dn = self.target[0] - self.east, self.target[1] - self.north
        distance = math.hypot(de, dn)
        part = min(1.0, self.speed * dt / distance) if distance else 0.0
        self.east += part * de
        self.north += part * dn
        climb = self.target[2] - self.alt
        self.alt += max(-CLIMB * dt, min(CLIMB * dt, climb))

    def send(self, mav: object, boot_ms: int) -> None:
        lat = self.home[0] + self.north / M_PER_DEG
        lon = self.home[1] + self.east / self.scale
        lat7, lon7, alt = round(lat * 1e7), round(lon * 1e7), self.alt
        mav.attitude_send(boot_ms, 0.0, 0.0, self.yaw, 0.0, 0.0, 0.0)
        mav.global_position_int_send(
            boot_ms,
            lat7,
            lon7,
            round(alt * 1e3),
            round(alt * 1e3),
            *(0, 0, 0, 0),
        )
        mav.sim_state_send(
            *(1.0, 0.0, 0.0, 0.0),
            *(0.0, 0.0, self.yaw),
            *(0.0, 0.0, 0.0),
            *(0.0, 0.0, 0.0),
            *(lat, lon, alt),
            *(0.0, 0.0),
            *(0.0, 0.0, 0.0),
            lat_int=lat7,
            lon_int=lon7,
        )


def main() -> None:
    program = sys.argv[1]
    options = dict(zip(sys.argv[2:-1], sys.argv[3:], strict=True))
    port = 5760 + 10 * int(options["--instance"])
    link = mavutil.mavlink_connection(f"tcpin:127.0.0.1:{port}")
    vehicle = Vehicle(program, options["--home"])
    kind = MAV.MAV_TYPE_GROUND_ROVER
    if vehicle.copter:
        kind = MAV.MAV_TYPE_QUADROTOR
    start = due = time.monotonic()
    tick = 0
    while True:
        while (m := link.recv_msg()) is not None:
            vehicle.receive(m)
        vehicle.step(1 / RATE_HZ)
        if tick % (RATE_HZ // 2) == 0:
            base = MAV.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED
            base |= MAV.MAV_MODE_FLAG_SAFETY_ARMED if vehicle.armed else 0
            link.mav.heartbeat_send(
                kind, MAV.MAV_AUTOPILOT_ARDUPILOTMEGA, base, vehicle.mode, 4
            )
            link.mav.ekf_status_report_send(0x33F, *(0.1,) * 5)
        vehicle.send(link.mav, round((time.monotonic() - start) * 1e3) + 1)
        tick += 1
        due += 1 / RATE_HZ
        time.sleep(max(0.0, due - time.monotonic()))


if __name__ == "__main__":
    main()
