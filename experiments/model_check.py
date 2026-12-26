"""Model check: wind and water current act on the simulated vehicles.

Trial function for the experiment runner (``mission_dt.bench``). Each case
starts one ArduPilot simulator and looks at the true state of the vehicle
(``SIM_STATE``):

- a boat with its motor stopped must drift with the current that was
  configured, and must stay in place without one;
- a quadcopter in hover must lean against the wind that was configured,
  and must hold its position with and without it.

The random conditions of experiment X1 use wind and current only if this
check passes. It needs the simulators of ``scripts/setup_ardupilot.sh``.
"""

from __future__ import annotations

import math
import statistics
import tempfile
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pymavlink import mavutil

from mission_dt.bench.records import TrialOutput
from mission_dt.model import M_PER_DEG
from mission_dt.sitl.plan import SURFACE
from mission_dt.sitl.simulators import Simulators, SimVehicle

MAV = mavutil.mavlink
METHOD = "simulator"
INSTANCE = 0
HOME = (-30.0577, -51.1729)
ALTITUDE_M = 20.0
SETTLE_S = 20.0
RATE_HZ = 10
EKF_READY = 0x01 | 0x02 | 0x10
"""Attitude, horizontal velocity and horizontal position are valid."""

DRIFT_TOLERANCE = 0.1
STILL_MPS = 0.05
HOVER_M = 3.0
CALM_LEAN_DEG = 2.0
WINDY_LEAN_DEG = 5.0


@dataclass(frozen=True)
class Sample:
    """True state at one instant: metres from the start, lean, speed."""

    t: float
    east_m: float
    north_m: float
    lean_deg: float


@dataclass(frozen=True)
class Observed:
    """What a vehicle did while it was watched."""

    drift_east_mps: float
    drift_north_mps: float
    lean_deg: float
    moved_m: float

    @property
    def drift_mps(self) -> float:
        """Speed of the drift."""
        return math.hypot(self.drift_east_mps, self.drift_north_mps)


def observe(samples: Sequence[Sample]) -> Observed:
    """Summarise the drift, the lean and the distance from the start."""
    if len(samples) < 2 or samples[-1].t <= samples[0].t:
        raise ValueError("too few true states")
    first, last = samples[0], samples[-1]
    span = last.t - first.t
    return Observed(
        drift_east_mps=(last.east_m - first.east_m) / span,
        drift_north_mps=(last.north_m - first.north_m) / span,
        lean_deg=statistics.median(s.lean_deg for s in samples),
        moved_m=max(
            math.hypot(s.east_m - first.east_m, s.north_m - first.north_m)
            for s in samples
        ),
    )


def problems(domain: str, speed_mps: float, seen: Observed) -> list[str]:
    """Return what does not agree with the configured wind or current.

    The current flows to the north in every case.
    """
    found = []
    if domain == SURFACE:
        allowed = max(STILL_MPS, DRIFT_TOLERANCE * speed_mps)
        error = math.hypot(
            seen.drift_east_mps, seen.drift_north_mps - speed_mps
        )
        if error > allowed:
            found.append(
                f"the boat drifts at {seen.drift_mps:.2f} m/s "
                f"(east {seen.drift_east_mps:.2f}, "
                f"north {seen.drift_north_mps:.2f}) "
                f"in a current of {speed_mps:g} m/s to the north"
            )
        return found
    if seen.moved_m > HOVER_M:
        found.append(f"the quadcopter moved {seen.moved_m:.1f} m in hover")
    if speed_mps == 0.0 and seen.lean_deg > CALM_LEAN_DEG:
        found.append(f"it leans {seen.lean_deg:.1f} degrees without wind")
    if speed_mps > 0.0 and seen.lean_deg < WINDY_LEAN_DEG:
        found.append(f"it leans only {seen.lean_deg:.1f} degrees in the wind")
    return found


def parameters(domain: str, speed_mps: float) -> dict[str, float]:
    """Return the ArduPilot parameters of the case.

    Both flow to the north; ArduPilot declares where they come from, 180
    degrees. The wind is the same at every
    altitude, without turbulence.
    """
    if domain == SURFACE:
        return {"SIM_TIDE_SPEED": speed_mps, "SIM_TIDE_DIR": 180}
    return {
        "SIM_WIND_SPD": speed_mps,
        "SIM_WIND_DIR": 180,
        "SIM_WIND_TURB": 0,
        "SIM_WIND_T": 1,
    }


class _Probe:
    """Direct MAVLink connection to one simulator."""

    def __init__(self, vehicle: SimVehicle, timeout_s: float) -> None:
        self.domain = vehicle.domain
        self.end = time.monotonic() + timeout_s
        self.mav = self._connect(vehicle.url)
        self.mav.wait_heartbeat(timeout=timeout_s)
        self._command(
            MAV.MAV_CMD_SET_MESSAGE_INTERVAL,
            MAV.MAVLINK_MSG_ID_SIM_STATE,
            1e6 / RATE_HZ,
        )
        self._command(
            MAV.MAV_CMD_SET_MESSAGE_INTERVAL,
            MAV.MAVLINK_MSG_ID_EKF_STATUS_REPORT,
            1e6,
        )

    def _connect(self, url: str) -> Any:
        while True:
            try:
                return mavutil.mavlink_connection(url, source_system=255)
            except ConnectionRefusedError:
                self._check_time("no connection")
                time.sleep(0.5)

    def _check_time(self, what: str) -> None:
        if time.monotonic() > self.end:
            raise RuntimeError(f"{what} in time")

    def _command(self, number: int, *values: float) -> None:
        padded = [*values, *[0.0] * (7 - len(values))]
        self.mav.mav.command_long_send(
            self.mav.target_system,
            self.mav.target_component,
            number,
            0,
            *padded,
        )

    def _receive(self, kind: str) -> Any:
        return self.mav.recv_match(type=kind, blocking=True, timeout=1)

    def arm(self) -> None:
        """Wait for the position estimate, then arm in GUIDED."""
        while True:
            m = self._receive("EKF_STATUS_REPORT")
            if m and m.flags & EKF_READY == EKF_READY:
                break
            self._check_time("no position estimate")
        while True:
            self.mav.set_mode("GUIDED")
            self.mav.arducopter_arm()
            m = self._receive("HEARTBEAT")
            if (
                m
                and m.base_mode & MAV.MAV_MODE_FLAG_SAFETY_ARMED
                and mavutil.mode_string_v10(m) == "GUIDED"
            ):
                return
            self._check_time("not armed")

    def settle(self) -> None:
        """Stop the motor of the boat, or take off and hover."""
        if self.domain == SURFACE:
            self.mav.set_mode("HOLD")
        else:
            self._command(
                MAV.MAV_CMD_NAV_TAKEOFF, 0, 0, 0, 0, 0, 0, ALTITUDE_M
            )
            start = self._state().alt
            while self._state().alt - start < ALTITUDE_M - 1.0:
                self._check_time("did not reach its altitude")
        self.watch(SETTLE_S)

    def _state(self) -> Any:
        while True:
            m = self._receive("SIM_STATE")
            if m:
                return m
            self._check_time("no true state")

    def watch(self, seconds: float) -> list[Sample]:
        """Collect the true states during ``seconds``."""
        scale = M_PER_DEG * math.cos(math.radians(HOME[0]))
        end = time.time() + seconds
        samples = []
        while time.time() < end:
            m = self._state()
            samples.append(
                Sample(
                    t=time.time(),
                    east_m=(m.lon_int / 1e7 - HOME[1]) * scale,
                    north_m=(m.lat_int / 1e7 - HOME[0]) * M_PER_DEG,
                    lean_deg=math.degrees(math.hypot(m.roll, m.pitch)),
                )
            )
        return samples


def model_check(
    params: Mapping[str, Any], method: str, seed: int
) -> TrialOutput:
    """Watch one vehicle in one condition (see the module)."""
    if method != METHOD:
        raise ValueError(f"the model check has one method, {METHOD!r}")
    domain = str(params["domain"])
    if params["condition"] not in ("calm", "moving"):
        raise ValueError(f"unknown condition {params['condition']!r}")
    moving = params["condition"] == "moving"
    flow = "current_mps" if domain == SURFACE else "wind_mps"
    speed = float(params[flow]) if moving else 0.0
    vehicle = SimVehicle(
        id=f"check-{domain}",
        domain=domain,
        instance=INSTANCE,
        lat=HOME[0],
        lon=HOME[1],
        heading_deg=90.0,
        parameters=parameters(domain, speed),
    )
    with (
        tempfile.TemporaryDirectory(prefix="mdt-check-") as folder,
        Simulators([vehicle], Path(folder)),
    ):
        probe = _Probe(vehicle, float(params["ready_s"]))
        probe.arm()
        probe.settle()
        seen = observe(probe.watch(float(params["watch_s"])))
    found = problems(domain, speed, seen)
    return TrialOutput(
        metrics={
            "failures": len(found),
            "drift_mps": seen.drift_mps,
            "lean_deg": seen.lean_deg,
            "moved_m": seen.moved_m,
        },
        notes={"problems": found},
    )
