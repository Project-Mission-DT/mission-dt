"""Starts and stops one ArduPilot simulator (SITL) per vehicle.

Each simulator is one process of the programs built by
``scripts/setup_ardupilot.sh``, in a folder of its own. Instance ``i``
answers MAVLink on TCP port 5760 + 10 i. The simulators of missions that
run at the same time need different instances.
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from types import TracebackType

ROOT = Path(__file__).resolve().parents[2]
FIRST_PORT = 5760
PORTS_PER_INSTANCE = 10
BINARY = {"surface": "ardurover", "aerial": "arducopter"}
FRAME = {"surface": "motorboat", "aerial": "quad"}
PARAMETERS = {
    "surface": ROOT / "configs" / "sitl_boat.parm",
    "aerial": ROOT / "configs" / "sitl_copter.parm",
}
STOP_TIMEOUT_S = 10.0


@dataclass(frozen=True)
class SimVehicle:
    """One simulated vehicle and where it starts.

    ``parameters`` are ArduPilot parameters added to those of its domain,
    such as ``SIM_WIND_SPD``.
    """

    id: str
    domain: str
    instance: int
    lat: float
    lon: float
    heading_deg: float
    parameters: Mapping[str, float] = field(default_factory=dict)

    @property
    def port(self) -> int:
        """TCP port on which its simulator answers."""
        return FIRST_PORT + PORTS_PER_INSTANCE * self.instance

    @property
    def url(self) -> str:
        """MAVLink address of the vehicle."""
        return f"tcp:127.0.0.1:{self.port}"


def binaries_folder() -> Path:
    """Folder of the simulators: ``MDT_ARDUPILOT`` or the default."""
    default = Path.home() / "ardupilot-4.7.1" / "bin"
    return Path(os.environ.get("MDT_ARDUPILOT") or default)


def command(
    vehicle: SimVehicle, binaries: Path, parameters: Sequence[Path]
) -> list[str]:
    """Command line of the simulator of one vehicle."""
    return [
        str(binaries / BINARY[vehicle.domain]),
        "--wipe",
        "--model",
        FRAME[vehicle.domain],
        "--instance",
        str(vehicle.instance),
        "--home",
        f"{vehicle.lat:.7f},{vehicle.lon:.7f},0,{vehicle.heading_deg:.1f}",
        "--defaults",
        ",".join(map(str, parameters)),
    ]


def port_is_free(port: int) -> bool:
    """Tell whether a simulator can listen on the port."""
    with socket.socket() as probe:
        if sys.platform != "win32":  # as ArduPilot does
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind(("127.0.0.1", port))
        except OSError:
            return False
    return True


class Simulators:
    """The simulators of one mission; use it in a ``with`` block."""

    def __init__(
        self,
        vehicles: Sequence[SimVehicle],
        folder: Path,
        binaries: Path | None = None,
    ) -> None:
        self.vehicles = tuple(vehicles)
        self.folder = folder.resolve()  # each simulator runs in its own
        self.binaries = binaries or binaries_folder()
        self._running: dict[str, subprocess.Popen[bytes]] = {}

    def __enter__(self) -> Simulators:
        try:
            for vehicle in self.vehicles:
                self._start(vehicle)
        except BaseException:
            self.stop()
            raise
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self.stop()

    @property
    def pids(self) -> dict[str, int]:
        """Process of each vehicle."""
        return {name: p.pid for name, p in self._running.items()}

    def dead(self) -> list[str]:
        """Vehicles whose simulator ended by itself."""
        return [n for n, p in self._running.items() if p.poll() is not None]

    def stop(self) -> None:
        """End every simulator."""
        for process in self._running.values():
            process.terminate()
        for process in self._running.values():
            try:
                process.wait(timeout=STOP_TIMEOUT_S)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

    def _start(self, vehicle: SimVehicle) -> None:
        # with the port taken, the adapter would talk to another simulator
        if not port_is_free(vehicle.port):
            raise RuntimeError(
                f"port {vehicle.port} is in use: is another flight running?"
            )
        folder = self.folder / vehicle.id
        folder.mkdir(parents=True)
        parameters = [PARAMETERS[vehicle.domain]]
        if vehicle.parameters:
            extra = folder / "extra.parm"
            extra.write_text(
                "".join(f"{k} {v}\n" for k, v in vehicle.parameters.items()),
                encoding="utf-8",
            )
            parameters.append(extra)
        with (folder / "simulator.log").open("wb") as log:
            self._running[vehicle.id] = subprocess.Popen(
                command(vehicle, self.binaries, parameters),
                cwd=folder,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
            )
