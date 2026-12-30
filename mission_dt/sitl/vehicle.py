"""A simulated ArduPilot vehicle that follows a route or a track.

It is the adapter of a physical vehicle (``mission_dt.mavlink_adapter``)
with one difference: the vehicle flies its own route, which the
autopilot follows from point to point. The commands of the core are
received and their delay is measured, but they do not move the vehicle.
So the same flight can be judged later under any loss.
"""

from __future__ import annotations

import math
import threading
from dataclasses import asdict
from typing import Any

from pymavlink import mavutil

from ..mavlink_adapter import MavlinkAdapter
from ..mission.geometry import LocalFrame
from ..model import M_PER_DEG
from ..record.format import EVENT_ENVIRONMENT
from .environment import Conditions, Environment, parameters
from .plan import SURFACE, Goal, Route, TimedTrack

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
POSITION_AND_VELOCITY = (
    MAV.POSITION_TARGET_TYPEMASK_AX_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_AY_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_AZ_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_YAW_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_YAW_RATE_IGNORE
)
VELOCITY_ONLY = (
    POSITION_AND_VELOCITY
    | MAV.POSITION_TARGET_TYPEMASK_X_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_Y_IGNORE
    | MAV.POSITION_TARGET_TYPEMASK_Z_IGNORE
)
GOAL_PERIOD_S = 0.24
"""A vehicle on a track gets a new goal this often."""

PULL_PER_S = 0.4
"""Speed that a boat adds towards its place, for each metre of distance."""

BOAT_SPEED_MPS = 3.0
"""Largest speed asked of a boat on a track."""

BATTERY = "battery"
"""Signal of a track that replaces the voltage in the telemetry."""

REACHED_M = {"surface": 3.0, "aerial": 2.0}
"""Distance at which a point of the route counts as reached."""

RESEND_S = 5.0
"""The current point is sent again this often, in case it was lost."""

ALTITUDE_SLACK_M = 1.0

WEATHER_PERIOD_S = 0.25
"""The conditions at the place of the vehicle are looked up this often."""

WEATHER_RESEND_S = 10.0
"""They are sent again after this time, in case a message was lost."""


class RouteVehicle(MavlinkAdapter):
    """Adapter of one simulated vehicle that follows a route.

    ``samples`` holds, for each position message, its arrival (Unix time)
    and the time of the simulated autopilot, in seconds. Their ratio
    tells whether the simulator keeps up with real time. ``altitude`` and
    ``lean_deg`` are the last ones reported. With an ``environment``, the
    wind and the current of its simulator follow its true position.
    """

    def __init__(
        self,
        name: str,
        url: str,
        route: Route | TimedTrack,
        domain: str,
        environment: Environment | None = None,
        frame: LocalFrame | None = None,
        **options: Any,
    ) -> None:
        self.route = route
        self.environment = environment
        self._frame = frame
        self._weather: Conditions | None = None
        self._looked = self._told = -math.inf
        self.samples: list[tuple[float, float]] = []
        self.truth_times: list[float] = []
        self.altitude = 0.0
        self.lean_deg = 0.0
        self.points_reached = 0
        self._moving = threading.Event()
        self._t0 = math.inf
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

    def follow(self, t0: float) -> None:
        """Start the route; ``t0`` is the start of the mission."""
        self._t0 = t0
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
        signals = self._true_signals(t_rx)
        if BATTERY in signals:
            self.vb = round(signals[BATTERY], 2)
        super()._publish(gpi, t_rx)
        if self._moving.is_set():
            self._advance(gpi.lat / 1e7, gpi.lon / 1e7, t_rx)

    def _advance(self, lat: float, lon: float, now: float) -> None:
        """Send the vehicle to where its route or track asks."""
        if isinstance(self.route, Route):
            self._next_point(self.route, lat, lon, now)
        elif now - self._sent >= GOAL_PERIOD_S:
            self._sent = now
            self._keep_track(self.route.goal(now - self._t0), lat, lon)

    def _keep_track(self, goal: Goal, lat: float, lon: float) -> None:
        """Ask for the place and the velocity that the track gives now.

        ArduRover takes a velocity or a place, not both, so the velocity
        of a boat includes what corrects its place.
        """
        ve, vn, mask = goal.east_mps, goal.north_mps, POSITION_AND_VELOCITY
        if self.domain == SURFACE:
            mask = VELOCITY_ONLY
            scale = M_PER_DEG * math.cos(math.radians(lat))
            ve += PULL_PER_S * (goal.lon - lon) * scale
            vn += PULL_PER_S * (goal.lat - lat) * M_PER_DEG
            over = math.hypot(ve, vn) / BOAT_SPEED_MPS
            if over > 1.0:
                ve, vn = ve / over, vn / over
        with self._tx:
            self.mav.mav.set_position_target_global_int_send(
                0,
                self.mav.target_system,
                self.mav.target_component,
                MAV.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,
                mask,
                round(goal.lat * 1e7),
                round(goal.lon * 1e7),
                goal.altitude_m,
                *(vn, ve, -goal.up_mps),
                *(0, 0, 0, 0, 0),
            )

    def _true_signals(self, t_rx: float) -> dict[str, float]:
        """Signals that the track declares: they are true by definition."""
        if isinstance(self.route, Route):
            return {}
        return self.route.signals_at(t_rx - self._t0)

    def _feel(self, lat: float, lon: float, now: float) -> None:
        """Give the simulator the wind and current of where it is.

        Before the start, it feels the mean wind of its place.
        """
        if self.environment is None or self._frame is None or lat == 0.0:
            return
        t = now - self._t0 if self._moving.is_set() else 0.0
        conditions = self.environment.at(t, self._frame.to_local(lat, lon))
        changed = conditions.differs(self._weather)
        if not changed and now - self._told < WEATHER_RESEND_S:
            return
        before = self._weather if changed else None
        surface = self.domain == SURFACE
        with self._tx:
            for name, value in parameters(conditions, before, surface):
                self.mav.mav.param_set_send(
                    self.mav.target_system,
                    self.mav.target_component,
                    name.encode("ascii"),
                    value,
                    MAV.MAV_PARAM_TYPE_REAL32,
                )
        self._told = now
        if changed:
            self._weather = conditions
            if self.recorder is not None:
                self.recorder.event(
                    EVENT_ENVIRONMENT,
                    now,
                    {"vehicle": self.aid, **asdict(conditions)},
                )

    def _next_point(
        self, route: Route, lat: float, lon: float, now: float
    ) -> None:
        """Go on to the next point when the current one was reached."""
        points = route.points_deg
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
                route.altitude_m,
                *(0, 0, 0, 0, 0, 0, 0, 0),
            )

    def _handle(self, m: Any, t_rx: float) -> None:
        kind = m.get_type()
        if kind == "GLOBAL_POSITION_INT":
            self.samples.append((t_rx, m.time_boot_ms / 1e3))
            self.altitude = m.relative_alt / 1e3
        elif kind == "SIM_STATE":
            self.truth_times.append(t_rx)
            if t_rx - self._looked >= WEATHER_PERIOD_S:
                self._looked = t_rx
                self._feel(m.lat_int / 1e7, m.lon_int / 1e7, t_rx)
        elif kind == "ATTITUDE":
            self.lean_deg = math.degrees(math.hypot(m.roll, m.pitch))
        super()._handle(m, t_rx)

    def shutdown(self) -> None:
        """Close the connections; the simulator ends by itself."""
        self.cli.loop_stop()
        self.cli.disconnect()
        self.mav.close()
