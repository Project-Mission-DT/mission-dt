"""Load test: how many simulated missions one computer can fly at once.

Trial function for the experiment runner (``mission_dt.bench``). It flies
``missions`` copies of a mission side by side, one process each
(``mission_dt.sitl.flight``), and measures whether the simulators keep up
with real time, whether the true state has gaps and whether the frames of
the core are on time.

It needs Linux, Mosquitto and the simulators built by
``scripts/setup_ardupilot.sh``. The files of the flights go to the folder
``MDT_LOAD_FOLDER`` (default ``results/scratch/load-test``).
"""

from __future__ import annotations

import datetime as dt
import json
import math
import os
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from mission_dt.bench.records import TrialOutput
from mission_dt.sitl import GO, READY, RECORD, RESULT, measure
from mission_dt.sitl.simulators import binaries_folder

ROOT = Path(__file__).resolve().parents[1]
METHOD = "platform"
LEAD_S = 2.0
"""Time between the last mission ready and the common start."""

POLL_S = 1.0


def _folder(name: str) -> Path:
    base = os.environ.get("MDT_LOAD_FOLDER") or str(
        ROOT / "results" / "scratch" / "load-test"
    )
    stamp = dt.datetime.now(dt.UTC).strftime("%Y%m%dT%H%M%SZ")
    path = Path(base) / f"{stamp}-{name}"
    path.mkdir(parents=True)
    return path


class _Machine:
    """Use of the processors and lowest free memory during a flight."""

    def __init__(self) -> None:
        self.cpu: list[float] = []
        self.free_mib = math.inf
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._thread.join()

    def _run(self) -> None:
        last = _cpu_times()
        while not self._stop.wait(POLL_S):
            now = _cpu_times()
            self.cpu.append(measure.busy_fraction(last, now))
            last = now
            text = Path("/proc/meminfo").read_text(encoding="ascii")
            self.free_mib = min(
                self.free_mib, measure.parse_available_mib(text)
            )


def _cpu_times() -> measure.CpuTimes:
    return measure.parse_cpu_times(
        Path("/proc/stat").read_text(encoding="ascii")
    )


def _command(
    params: Mapping[str, Any], seed: int, index: int, folder: Path
) -> list[str]:
    return [
        *(sys.executable, "-m", "mission_dt.sitl.flight"),
        str(ROOT / str(params["mission"])),
        str(ROOT / str(params["routes"])),
        str(folder),
        *("--index", str(index), "--seed", str(seed)),
        *("--duration", str(params["duration_s"])),
        "--wait-go",
    ]


def _tail(path: Path, lines: int = 5) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "no output"
    return " | ".join(text.strip().splitlines()[-lines:])


def _start_together(
    processes: Sequence[subprocess.Popen[bytes]],
    folders: Sequence[Path],
    timeout_s: float,
) -> None:
    """Wait until every mission is ready and give the same start to all."""
    end = time.monotonic() + timeout_s
    while not all((f / READY).exists() for f in folders):
        for process, folder in zip(processes, folders, strict=True):
            if process.poll() is not None:
                raise RuntimeError(
                    f"{folder.name} ended before the start: "
                    f"{_tail(folder / 'output.log')}"
                )
        if time.monotonic() > end:
            raise RuntimeError("the missions were not ready in time")
        time.sleep(0.2)
    start = f"{time.time() + LEAD_S:.6f}"
    for folder in folders:
        draft = folder / f"{GO}.tmp"
        draft.write_text(start, encoding="ascii")
        draft.rename(folder / GO)


def _fly_together(
    params: Mapping[str, Any], seed: int, missions: int, base: Path
) -> tuple[list[dict[str, Any]], _Machine]:
    """Fly the missions side by side and return their results."""
    folders = [base / f"mission-{i + 1:02d}" for i in range(missions)]
    processes: list[subprocess.Popen[bytes]] = []
    try:
        for index, folder in enumerate(folders):
            folder.mkdir()
            with (folder / "output.log").open("wb") as log:
                processes.append(
                    subprocess.Popen(
                        _command(params, seed, index, folder),
                        cwd=ROOT,
                        stdin=subprocess.DEVNULL,
                        stdout=log,
                        stderr=subprocess.STDOUT,
                    )
                )
        _start_together(processes, folders, float(params["ready_s"]))
        time.sleep(LEAD_S)
        machine = _Machine()
        time.sleep(float(params["duration_s"]))
        machine.stop()
        for process in processes:
            process.wait(timeout=float(params["ready_s"]))
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
        for process in processes:
            process.wait(timeout=60)
    results = []
    for folder in folders:
        path = folder / RESULT
        if not path.exists():
            raise RuntimeError(
                f"{folder.name} failed: {_tail(folder / 'output.log')}"
            )
        results.append(json.loads(path.read_text(encoding="utf-8")))
    return results, machine


def summarise(
    results: Sequence[Mapping[str, Any]],
    cpu: Sequence[float],
    free_mib: float,
) -> dict[str, float]:
    """Metrics of a level: the worst mission and the worst vehicle."""
    vehicles = [v for r in results for v in r["vehicles"].values()]
    verdicts = [v for r in results for v in r["verdicts"].values()]
    return {
        "real_time_min": min(v["real_time_factor"] for v in vehicles),
        "truth_gap_max_ms": max(v["largest_gap_ms"] for v in vehicles),
        "late_p99_ms": max(v["late_p99_ms"] for v in vehicles),
        "unsettled": sum(v["met"] is None for v in verdicts),
        "frame_p99_ms": max(r["frame_p99_ms"] for r in results),
        "overruns": sum(r["overruns"] for r in results),
        "telemetry_p99_ms": max(r["telemetry_p99_ms"] for r in results),
        "violations": sum(v["met"] is False for v in verdicts),
        "cpu_mean": sum(cpu) / len(cpu) if cpu else 0.0,
        "cpu_max": max(cpu, default=0.0),
        "cpus_simulators": sum(r["cpu_simulators"] for r in results),
        "cpus_platform": sum(r["cpu_platform"] for r in results),
        "free_memory_min_mib": free_mib if math.isfinite(free_mib) else 0.0,
        "record_mib": max(r["record_mib"] for r in results),
    }


def _clean(base: Path, keep: bool) -> None:
    """Remove what the simulators wrote, and the records unless kept.

    Each simulator writes logs of its own, hundreds of megabytes in all.
    """
    for folder in base.iterdir():
        for item in folder.iterdir():
            if item.is_dir():
                shutil.rmtree(item)
            elif item.name == RECORD and not keep:
                item.unlink()


def load_test(
    params: Mapping[str, Any], method: str, seed: int
) -> TrialOutput:
    """Fly ``missions`` missions side by side (one level of the test)."""
    if method != METHOD:
        raise ValueError(f"the load test has one method, {METHOD!r}")
    missions = int(params["missions"])
    base = _folder(f"{missions:02d}-missions")
    results, machine = _fly_together(params, seed, missions, base)
    _clean(base, keep=missions == 1)
    return TrialOutput(
        metrics=summarise(results, machine.cpu, machine.free_mib),
        raw={"missions": results, "cpu": machine.cpu},
        notes={"folder": base.name, "simulators": simulators_version()},
    )


def simulators_version() -> str:
    """Version of the simulators, as written by the setup script."""
    try:
        path = binaries_folder() / "version.txt"
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return "unknown"
