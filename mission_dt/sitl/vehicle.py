"""A simulated ArduPilot vehicle that follows a route.

It is the adapter of a physical vehicle (``mission_dt.mavlink_adapter``)
with one difference: the vehicle flies its own route, which the
autopilot follows from point to point. The commands of the core are
received and their delay is measured, but they do not move the vehicle.
So the same flight can be judged later under any loss.
"""

from __future__ import annotations

import math
import threading
from typing import Any

from pymavlink import mavutil

from ..mavlink_adapter import MavlinkAdapter
from ..model import M_PER_DEG
from .plan import SURFACE, Route

MAV = mavutil.mavlink
POSITION_ONLY = (
    MAV.POSITION_TARGET_TYPEMASK_VX_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_VY_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_VZ_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_AX_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_AY_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_AZ_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_YAW_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_YAW_RATE_IGNORE
)
REACHED_M = {"surface": 3.0, "aerial": 2.0}
"""Distance at which a point of the route counts as reached."""

RESEND_S = 5.0
"""The current point is sent again this often, in case it was lost."""

ALTITUDE_SLACK_M = 1.0


class RouteVehicle(MavlinkAdapter):
    """Adapter of one simulated vehicle that follows a route.

    ``samples`` holds, for each position message, its arrival (Unix time)
    and the time of the simulated autopilot, in seconds. Their ratio
    tells whether the simulator keeps up with real time. ``altitude`` and
    ``lean_deg`` are the last ones reported.
    """

    def __init__(
        self, name: str, url: str, route: Route, domain: str, **options: Any
    ) -> None:
        self.route = route
        self.samples: list[tuple[float, float]] = []
        self.truth_times: list[float] = []
        self.altitude = 0.0
        self.lean_deg = 0.0
        self.points_reached = 0
        self._moving = threading.Event()
        self._next = 1
        self._sent = -math.inf
        super().__init__(name, url, domain=domain, **options)

    def at_altitude(self) -> bool:
        """Tell whether it reached the altitude of its route.

        A quadcopter still on the ground gets the order to take off.
        ArduCopter disarms after ten seconds there, so the order arms it
        too, and it is meant to be repeated until it works.
        """
        if self.domain == SURFACE:
            return True
        if self.altitude < ALTITUDE_SLACK_M:
            self._take_off()
        return self.altitude >= self.route.altitude_m - ALTITUDE_SLACK_M

    def follow(self) -> None:
        """Start the route."""
        self._moving.set()

    def _take_off(self) -> None:
        with self._tx:
            self.mav.set_mode("GUIDED")
            self.mav.arducopter_arm()
            self.mav.mav.command_long_send(
                self.mav.target_system,
                self.mav.target_component,
                MAV.MAV_CMD_NAV_TAKEOFF,
                *(0, 0, 0, 0, 0, 0, 0),
                self.route.altitude_m,
            )

    def _send_cmd(self, tau: float, alpha: float) -> None:
        """Do nothing: the route moves the vehicle, not the core."""

    def _apply_act(self, a: dict[str, Any], now: float) -> None:
        self.act_latencies.append(now - a["t_pub"])

    def _publish(self, gpi: Any, t_rx: float) -> None:
        super()._publish(gpi, t_rx)
        if self._moving.is_set():
            self._advance(gpi.lat / 1e7, gpi.lon / 1e7, t_rx)

    def _advance(self, lat: float, lon: float, now: float) -> None:
        """Go on to the next point when the current one was reached."""
        points = self.route.points_deg
        goal = points[self._next]
        north = (goal[0] - lat) * M_PER_DEG
        east = (goal[1] - lon) * M_PER_DEG * math.cos(math.radians(lat))
        if math.hypot(east, north) < REACHED_M[self.domain]:
            self.points_reached += 1
            self._next = (self._next + 1) % len(points)
            goal = points[self._next]
        elif now - self._sent < RESEND_S:
            return
        self._sent = now
        with self._tx:
            self.mav.mav.set_position_target_global_int_send(
                0,
                self.mav.target_system,
                self.mav.target_component,
                MAV.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,
                POSITION_ONLY,
                round(goal[0] * 1e7),
                round(goal[1] * 1e7),
                self.route.altitude_m,
                *(0, 0, 0, 0, 0, 0, 0, 0),
            )

    def _handle(self, m: Any, t_rx: float) -> None:
        kind = m.get_type()
        if kind == "GLOBAL_POSITION_INT":
            self.samples.append((t_rx, m.time_boot_ms / 1e3))
            self.altitude = m.relative_alt / 1e3
        elif kind == "SIM_STATE":
            self.truth_times.append(t_rx)
        elif kind == "ATTITUDE":
            self.lean_deg = math.degrees(math.hypot(m.roll, m.pitch))
        super()._handle(m, t_rx)

    def shutdown(self) -> None:
        """Close the connections; the simulator ends by itself."""
        self.cli.loop_stop()
        self.cli.disconnect()
        self.mav.close()
