"""Flies a few missions of X1 at the same time, one process each.

A flight that fails does not stop the others of its round. The folder of
a flight receives its tracks, its record and its result.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from mission_dt.sitl import GO, READY, RESULT

from .scenario import DURATION_S, Scenario

ROOT = Path(__file__).resolve().parents[2]
MISSION_FILE = ROOT / "configs" / "missions" / "x1.toml"
TRACKS = "tracks.toml"
MISSION = "mission.toml"
ABOUT = "scenario.json"
LOG = "output.log"

LEAD_S = 2.0
"""Time between the last mission ready and the common start."""

READY_S = 420.0
FINISH_S = 300.0
"""Longest waits before the start and after the end of the missions."""


@dataclass(frozen=True)
class Job:
    """One flight of a round.

    ``mission`` is the text of its own mission file, when it does not fly
    the one of X1, and ``about`` the JSON text of its scenario, with the
    environment.
    """

    name: str
    seed: int
    scenario: Scenario
    mission: str | None = None
    about: str | None = None


@dataclass(frozen=True)
class Outcome:
    """Result of one flight, or what went wrong."""

    name: str
    result: Mapping[str, Any] | None
    error: str = ""


def _command(
    job: Job, index: int, folder: Path, duration_s: float
) -> list[str]:
    return [
        *(sys.executable, "-m", "mission_dt.sitl.flight"),
        str(MISSION_FILE if job.mission is None else folder / MISSION),
        str(folder / TRACKS),
        str(folder),
        *("--index", str(index), "--seed", str(job.seed)),
        *("--duration", str(duration_s)),
        *("--parameters", json.dumps(job.scenario.conditions)),
        *(() if job.about is None else ("--scenario", str(folder / ABOUT))),
        "--wait-go",
    ]


def last_lines(path: Path, lines: int = 3) -> str:
    """End of a log, on one line."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "no output"
    return " | ".join(text.strip().splitlines()[-lines:]) or "no output"


@contextmanager
def _processes(
    jobs: Sequence[Job], folders: Sequence[Path], duration_s: float
) -> Iterator[list[subprocess.Popen[bytes]]]:
    running: list[subprocess.Popen[bytes]] = []
    try:
        for index, (job, folder) in enumerate(zip(jobs, folders, strict=True)):
            folder.mkdir(parents=True)
            (folder / TRACKS).write_text(
                job.scenario.to_toml(), encoding="utf-8"
            )
            for name, text in ((MISSION, job.mission), (ABOUT, job.about)):
                if text is not None:
                    (folder / name).write_text(text, encoding="utf-8")
            with (folder / LOG).open("wb") as log:
                running.append(
                    subprocess.Popen(
                        _command(job, index, folder, duration_s),
                        cwd=ROOT,
                        stdin=subprocess.DEVNULL,
                        stdout=log,
                        stderr=subprocess.STDOUT,
                        start_new_session=True,
                    )
                )
        yield running
    finally:
        for process in running:
            _end(process)


def _end(process: subprocess.Popen[bytes]) -> None:
    """End a flight with its broker and its simulators.

    They share a process group, so none is left behind to take the ports
    of the next round.
    """
    with suppress(ProcessLookupError):
        os.killpg(process.pid, signal.SIGKILL)
    process.wait()


def _give_start(
    running: Sequence[subprocess.Popen[bytes]], folders: Sequence[Path]
) -> None:
    """Start every mission that is ready, once all are ready or ended."""
    end = time.monotonic() + READY_S
    while any(
        process.poll() is None and not (folder / READY).exists()
        for process, folder in zip(running, folders, strict=True)
    ):
        if time.monotonic() > end:
            break
        time.sleep(0.2)
    start = f"{time.time() + LEAD_S:.6f}"
    for process, folder in zip(running, folders, strict=True):
        if not (folder / READY).exists():
            _end(process)
            continue
        draft = folder / f"{GO}.tmp"
        draft.write_text(start, encoding="ascii")
        draft.rename(folder / GO)


def fly_round(
    jobs: Sequence[Job], base: Path, duration_s: float = DURATION_S
) -> list[Outcome]:
    """Fly the jobs side by side; each one uses the folder of its name."""
    folders = [base / job.name for job in jobs]
    with _processes(jobs, folders, duration_s) as running:
        _give_start(running, folders)
        end = time.monotonic() + LEAD_S + duration_s + FINISH_S
        for process in running:
            try:
                process.wait(timeout=max(0.1, end - time.monotonic()))
            except subprocess.TimeoutExpired:
                _end(process)
    outcomes = []
    for job, folder in zip(jobs, folders, strict=True):
        path = folder / RESULT
        try:
            result = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            error = last_lines(folder / LOG)
            outcomes.append(Outcome(job.name, None, error))
            continue
        outcomes.append(Outcome(job.name, result))
    return outcomes
