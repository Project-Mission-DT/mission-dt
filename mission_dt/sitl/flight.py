r"""Flies one mission with simulated ArduPilot vehicles and records it.

One process per mission: broker, core, adapters and recorder, plus one
simulator per vehicle. Missions that run side by side get different
indexes, which give each one its own loopback address for the broker and
its own simulator instances::

    python -m mission_dt.sitl.flight configs/missions/three-groups.toml \
        configs/flights/three-groups.toml results/scratch/flight

The folder receives ``mission.mcap`` (the record, ADR 0009),
``result.json`` (how well the computer kept up) and one folder per
vehicle with the log of its simulator.
"""

from __future__ import annotations

import argparse
import gc
import json
import math
import os
import re
import socket
import subprocess
import sys
import threading
import time
import tomllib
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from pathlib import Path
from types import TracebackType
from typing import Any

from ..bench.machine import git_state
from ..bench.stats import rank_percentile
from ..core import MissionDT
from ..mission import MissionSpec, parse_mission
from ..mission.alerts import alerts_of
from ..mission.geometry import LocalFrame
from ..record import RecordHeader
from ..record.__main__ import judge_record
from ..record.format import SCENARIO_FILE, TRACKS_FILE, TrueState
from ..record.reader import load_record
from ..record.recorder import MissionRecorder
from . import GO, READY, RECORD, RESULT, measure
from .environment import Environment
from .limits import observe_all
from .plan import SURFACE, Route, TimedTrack, load_routes
from .simulators import Simulators, SimVehicle
from .vehicle import RouteVehicle

MQTT_PORT = 1883
READY_TIMEOUT_S = 300.0
LEAD_S = 1.0
"""Time between the last vehicle ready and the start of the mission."""

STOP_TIMEOUT_S = 10.0
"""A vehicle still waiting for its simulator is left behind after this."""

TAIL_S = 2.0
"""The vehicles go on this long after the end, so that it is judged."""


class FlightError(RuntimeError):
    """Raised when a flight cannot start or did not finish."""


@dataclass(frozen=True)
class Flight:
    """What to fly, and where to write.

    ``duration_s`` replaces the duration of the mission, for short checks.
    ``parameters`` are ArduPilot parameters by domain, such as the wind.
    ``scenario_file`` is a JSON file kept in the record; its table
    ``environment`` (:class:`Environment`) moves the wind and the current
    with the place and the time.
    """

    mission_file: Path
    routes_file: Path
    folder: Path
    index: int = 0
    seed: int | None = None
    duration_s: float | None = None
    parameters: Mapping[str, Mapping[str, float]] = field(default_factory=dict)
    scenario_file: Path | None = None

    @property
    def host(self) -> str:
        """Address of the broker of this mission."""
        return f"127.0.1.{self.index + 1}"


def with_duration(text: str, duration_s: float) -> str:
    """Mission file with another duration, or a FlightError."""
    changed, count = re.subn(
        r"(?m)^duration_s\s*=.*$", f"duration_s = {duration_s:g}", text
    )
    if count != 1:
        raise FlightError("the mission file must have one duration_s line")
    return changed


@contextmanager
def steady_memory() -> Iterator[None]:
    """Keep Python's collector of cyclic garbage out of a mission.

    The collector stops every thread of the program at once, for longer
    as the lists of the mission grow: 40 ms with one mission and more than
    100 ms with six side by side. During such a stop the true state is not
    received. Almost all the memory is freed without it.
    """
    was_on = gc.isenabled()
    gc.collect()
    gc.disable()
    try:
        yield
    finally:
        if was_on:
            gc.enable()


class Broker:
    """Mosquitto of one mission; use it in a ``with`` block."""

    def __init__(self, host: str, folder: Path) -> None:
        self.host = host
        self.config = folder / "mosquitto.conf"
        self.log = folder / "mosquitto.log"
        self._process: subprocess.Popen[bytes] | None = None

    def __enter__(self) -> Broker:
        self.config.write_text(
            f"listener {MQTT_PORT} {self.host}\n"
            "allow_anonymous true\n"
            "set_tcp_nodelay true\n",
            encoding="utf-8",
        )
        with self.log.open("wb") as log:
            self._process = subprocess.Popen(
                ["mosquitto", "-c", str(self.config)],
                stdout=log,
                stderr=subprocess.STDOUT,
            )
        for _ in range(100):
            if self._process.poll() is not None:
                break
            try:
                with socket.create_connection((self.host, MQTT_PORT), 0.5):
                    return self
            except OSError:
                time.sleep(0.1)
        self.stop()
        text = self.log.read_text(encoding="utf-8", errors="replace")
        last = " | ".join(text.strip().splitlines()[-3:])
        raise FlightError(
            f"the broker did not start on {self.host}: {last or 'no output'}"
        )

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self.stop()

    @property
    def pid(self) -> int:
        """Process of the broker."""
        return self._process.pid if self._process else 0

    def stop(self) -> None:
        """End the broker."""
        if self._process is not None:
            self._process.terminate()
            self._process.wait(timeout=10)


class _Crew:
    """The adapters of a mission, one thread each."""

    def __init__(
        self,
        vehicles: Sequence[SimVehicle],
        routes: Mapping[str, Route | TimedTrack],
        host: str,
        recorder: MissionRecorder,
        environment: Environment | None = None,
        frame: LocalFrame | None = None,
    ) -> None:
        self.adapters: dict[str, RouteVehicle] = {}
        self.errors: list[str] = []
        self._environment, self._frame = environment, frame
        self._routes, self._host, self._recorder = routes, host, recorder
        self._ready = {v.id: threading.Event() for v in vehicles}
        self._threads = [
            threading.Thread(
                target=self._work, args=(v,), name=v.id, daemon=True
            )
            for v in vehicles
        ]
        for thread in self._threads:
            thread.start()

    def _work(self, vehicle: SimVehicle) -> None:
        name = vehicle.id
        try:
            adapter = RouteVehicle(
                name,
                vehicle.url,
                self._routes[name],
                vehicle.domain,
                environment=self._environment,
                frame=self._frame,
                mqtt_host=self._host,
                recorder=self._recorder,
            )
            self.adapters[name] = adapter
            adapter.prepare(READY_TIMEOUT_S)
            self._ready[name].set()
            adapter.run()
            adapter.shutdown()
        except Exception as exc:  # reported by wait_ready or by the flight
            self.errors.append(f"{name}: {exc!r}")
            self._ready[name].set()

    def check(self, simulators: Simulators) -> None:
        dead = [f"{n}: the simulator ended" for n in simulators.dead()]
        if self.errors or dead:
            raise FlightError("; ".join(self.errors + dead))

    def wait_ready(self, simulators: Simulators) -> None:
        """Wait until every vehicle is armed and at its altitude."""
        end = time.monotonic() + READY_TIMEOUT_S
        for name, ready in self._ready.items():
            while not ready.wait(1.0):
                self.check(simulators)
                if time.monotonic() > end:
                    raise FlightError(f"{name}: not ready in time")
        self.check(simulators)
        waiting = list(self.adapters.values())
        while waiting := [a for a in waiting if not a.at_altitude()]:
            self.check(simulators)
            if time.monotonic() > end:
                names = ", ".join(a.aid for a in waiting)
                raise FlightError(f"not at their altitude in time: {names}")
            time.sleep(1.0)

    def stop(self) -> None:
        for adapter in self.adapters.values():
            adapter.stop()
        end = time.monotonic() + STOP_TIMEOUT_S
        for thread in self._threads:
            thread.join(timeout=max(0.0, end - time.monotonic()))


def sim_vehicles(
    mission: MissionSpec,
    routes: Mapping[str, Route | TimedTrack],
    flight: Flight,
) -> list[SimVehicle]:
    """Place each vehicle at the start of its route, with its instance."""
    first = flight.index * len(mission.vehicles)
    return [
        SimVehicle(
            id=name,
            domain=vehicle.domain,
            instance=first + i,
            lat=routes[name].points_deg[0][0],
            lon=routes[name].points_deg[0][1],
            heading_deg=routes[name].heading_deg,
            parameters=flight.parameters.get(vehicle.domain, {}),
        )
        for i, (name, vehicle) in enumerate(mission.vehicles.items())
    ]


def fly(
    flight: Flight, wait_start: Callable[[], float] | None = None
) -> dict[str, Any]:
    """Fly one mission and return what was measured.

    ``wait_start`` is called when every vehicle is ready and returns the
    Unix time at which the mission starts, so that several missions can
    start together.
    """
    text = flight.mission_file.read_text(encoding="utf-8")
    if flight.duration_s is not None:
        text = with_duration(text, flight.duration_s)
    mission = parse_mission(tomllib.loads(text))
    routes = load_routes(flight.routes_file, mission)
    texts = {TRACKS_FILE: flight.routes_file.read_text(encoding="utf-8")}
    environment = None
    if flight.scenario_file is not None:
        texts[SCENARIO_FILE] = flight.scenario_file.read_text(encoding="utf-8")
        data = json.loads(texts[SCENARIO_FILE]).get("environment")
        environment = Environment.from_data(data) if data else None
    vehicles = sim_vehicles(mission, routes, flight)
    header = RecordHeader(
        mission_id=mission.id,
        mission_digest=mission.digest,
        seed=flight.seed,
        vehicles={
            v.id: {"domain": v.domain, "kind": "ardupilot-sitl"}
            for v in vehicles
        },
        conditions={"ardupilot": {k: dict(v) for k, v in _set(flight)}},
        code=git_state(Path(__file__).parent),
    )
    flight.folder.mkdir(parents=True, exist_ok=True)
    path = flight.folder / RECORD
    with (
        Broker(flight.host, flight.folder) as broker,
        Simulators(vehicles, flight.folder) as simulators,
        MissionRecorder(path, header, text, texts) as recorder,
    ):
        crew = _Crew(
            *(vehicles, routes, flight.host, recorder),
            *(environment, mission.frame),
        )
        try:
            crew.wait_ready(simulators)
            with steady_memory():
                core = MissionDT(host=flight.host, recorder=recorder)
                t0 = wait_start() if wait_start else time.time() + LEAD_S
                time.sleep(max(0.0, t0 - time.time()))
                recorder.start(t0)
                pids = [*simulators.pids.values()]
                before = _cpu(pids, broker.pid)
                for adapter in crew.adapters.values():
                    adapter.follow(t0)
                goals = {
                    name: (*route.points_deg[0], route.altitude_m)
                    for name, route in routes.items()
                }
                core.run(mission.duration_s, goals=goals)
                after = _cpu(pids, broker.pid)
                time.sleep(TAIL_S)
                crew.check(simulators)
                # The collector makes up for its rest when it returns, so
                # nothing may still be recorded then.
                crew.stop()
        finally:
            crew.stop()
    return _results(flight, mission, t0, core, crew.adapters, before, after)


def track_error_m(
    track: Route | TimedTrack,
    states: Sequence[TrueState],
    mission: MissionSpec,
    t0: float,
) -> dict[str, float] | None:
    """How far a vehicle was from the place that its track gives.

    It looks at one state in ten, five each second.
    """
    if isinstance(track, Route):
        return None
    errors = []
    for state in states[::10]:
        if t0 <= state.t <= t0 + mission.duration_s:
            goal = track.goal(state.t - t0)
            x, y = mission.frame.to_local(state.lat, state.lon)
            u, v = mission.frame.to_local(goal.lat, goal.lon)
            errors.append(math.hypot(x - u, y - v))
    if not errors:
        return None
    return {
        "p50": round(rank_percentile(errors, 50), 2),
        "p95": round(rank_percentile(errors, 95), 2),
        "max": round(max(errors), 2),
    }


def _set(flight: Flight) -> list[tuple[str, Mapping[str, float]]]:
    return [(k, v) for k, v in flight.parameters.items() if v]


def _cpu(pids: Sequence[int], broker: int) -> dict[str, float]:
    ticks = float(os.sysconf("SC_CLK_TCK"))
    return {
        "simulators": measure.process_cpu_s(pids, ticks),
        "platform": measure.process_cpu_s([os.getpid(), broker], ticks),
    }


def _results(
    flight: Flight,
    mission: MissionSpec,
    t0: float,
    core: Any,
    adapters: Mapping[str, RouteVehicle],
    before: Mapping[str, float],
    after: Mapping[str, float],
) -> dict[str, Any]:
    span = (t0, t0 + mission.duration_s)
    frames_ms = [x * 1e3 for x in core.frame_compute]
    latency_ms = [x * 1e3 for x in core.msg_latencies]
    path = flight.folder / RECORD
    record = load_record(path)
    truths = judge_record(record)
    observed = observe_all(record, mission)
    return {
        "mission": mission.id,
        "index": flight.index,
        "duration_s": mission.duration_s,
        "t0": t0,
        "vehicles": {
            name: {
                "real_time_factor": measure.real_time_factor(a.samples, span),
                "largest_gap_ms": measure.largest_gap(a.truth_times, span)
                * 1e3,
                "late_p99_ms": rank_percentile(
                    measure.lateness(a.samples, span), 99
                )
                * 1e3,
                "true_states": sum(
                    span[0] <= t <= span[1] for t in a.truth_times
                ),
                "points_reached": a.points_reached,
                "rejected": a.truth_rejected,
                "track_error_m": track_error_m(
                    a.route, record.truth[name], mission, t0
                ),
                "observed": asdict(observed[name]),
                "over_limits": observed[name].over(
                    mission.vehicles[name].limits, a.domain == SURFACE
                ),
            }
            for name, a in adapters.items()
        },
        "frames": core.frames,
        "overruns": core.frame_overruns,
        "frame_p50_ms": rank_percentile(frames_ms, 50),
        "frame_p99_ms": rank_percentile(frames_ms, 99),
        "frame_max_ms": max(frames_ms),
        "telemetry_p50_ms": rank_percentile(latency_ms, 50),
        "telemetry_p99_ms": rank_percentile(latency_ms, 99),
        "cpu_simulators": (after["simulators"] - before["simulators"])
        / mission.duration_s,
        "cpu_platform": (after["platform"] - before["platform"])
        / mission.duration_s,
        "record_mib": path.stat().st_size / 2**20,
        "verdicts": {
            name: {
                "met": truth.met,
                "reason": truth.reason,
                "violations": len(truth.violations),
                "when": [asdict(v) for v in truth.violations],
            }
            for name, truth in truths.items()
        },
        "alerts": alerts_of(mission, truths, record.truth, t0),
    }


def _wait_go(folder: Path) -> Callable[[], float]:
    """Say that the mission is ready and wait for the common start."""

    def wait() -> float:
        (folder / READY).touch()
        end = time.monotonic() + 2 * READY_TIMEOUT_S
        while not (folder / GO).exists():
            if time.monotonic() > end:
                raise FlightError("nobody gave the start")
            time.sleep(0.05)
        return float((folder / GO).read_text(encoding="ascii"))

    return wait


def main(argv: Sequence[str] | None = None) -> int:
    """Fly one mission from the command line."""
    parser = argparse.ArgumentParser(
        prog="python -m mission_dt.sitl.flight",
        description="Fly one mission with simulated ArduPilot vehicles.",
    )
    parser.add_argument("mission", type=Path, help="mission file (TOML)")
    parser.add_argument("routes", type=Path, help="routes file (TOML)")
    parser.add_argument("folder", type=Path, help="new folder for the results")
    parser.add_argument("--index", type=int, default=0)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--duration", type=float, metavar="S")
    parser.add_argument(
        "--parameters",
        type=json.loads,
        default={},
        help='ArduPilot parameters, as {"aerial": {"SIM_WIND_SPD": 8}}',
    )
    parser.add_argument(
        "--scenario",
        type=Path,
        help="JSON file with the environment, kept in the record",
    )
    parser.add_argument(
        "--wait-go",
        action="store_true",
        help="write the file 'ready' and wait for the file 'go'",
    )
    args = parser.parse_args(argv)
    flight = Flight(
        mission_file=args.mission,
        routes_file=args.routes,
        folder=args.folder,
        index=args.index,
        seed=args.seed,
        duration_s=args.duration,
        parameters=args.parameters,
        scenario_file=args.scenario,
    )
    try:
        result = fly(flight, _wait_go(args.folder) if args.wait_go else None)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    path = args.folder / RESULT
    path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    slowest = min(v["real_time_factor"] for v in result["vehicles"].values())
    print(f"done: {path}, slowest vehicle at {slowest:.3f} of real time")
    return 0


if __name__ == "__main__":
    sys.exit(main())
