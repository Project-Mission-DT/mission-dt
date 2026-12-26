"""How well a computer runs simulated missions: the measures of the load.

Pure functions over what a flight collects, so that they can be tested
without a simulator.
"""

from __future__ import annotations

import itertools
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

Span = tuple[float, float]

LATENESS_BLOCK_S = 10.0


class MeasureError(ValueError):
    """Raised when a flight did not leave enough data to measure."""


def real_time_factor(samples: Sequence[Span], span: Span) -> float:
    """Divide simulated by real time, inside ``span``.

    ``samples`` are pairs of arrival (Unix time) and time of the
    simulated autopilot, both in seconds. 1 means real time; a computer
    that is too slow gives less.
    """
    inside = [s for s in samples if span[0] <= s[0] <= span[1]]
    if len(inside) < 2 or inside[-1][0] <= inside[0][0]:
        raise MeasureError("too few position messages")
    (t0, boot0), (t1, boot1) = inside[0], inside[-1]
    return (boot1 - boot0) / (t1 - t0)


def largest_gap(times: Sequence[float], span: Span) -> float:
    """Longest time without a sample inside ``span``, ends included."""
    inside = [t for t in times if span[0] <= t <= span[1]]
    if not inside:
        raise MeasureError("no true state")
    points = [span[0], *inside, span[1]]
    return max(b - a for a, b in itertools.pairwise(points))


def lateness(samples: Sequence[Span], span: Span) -> list[float]:
    """Delay of each message inside ``span``, in seconds.

    It is what the arrival exceeds the shortest delay of the same ten
    seconds, so a simulator that slowly falls behind does not count here.
    The true state is dated by its arrival, so this is the error of its
    time: 10 ms are 0.1 m for a vehicle at 10 m/s.
    """
    blocks: dict[int, list[float]] = {}
    for t, boot in samples:
        if span[0] <= t <= span[1]:
            block = int((t - span[0]) // LATENESS_BLOCK_S)
            blocks.setdefault(block, []).append(t - boot)
    if not blocks:
        raise MeasureError("too few position messages")
    return [offset - min(b) for b in blocks.values() for offset in b]


@dataclass(frozen=True)
class CpuTimes:
    """Processor time of the whole computer since it started."""

    busy: float
    total: float


def parse_cpu_times(stat: str) -> CpuTimes:
    """Read the first line of ``/proc/stat``."""
    values = [float(v) for v in stat.split("\n", 1)[0].split()[1:9]]
    if len(values) < 5:
        raise MeasureError("unreadable /proc/stat")
    idle = values[3] + values[4]
    return CpuTimes(sum(values) - idle, sum(values))


def busy_fraction(before: CpuTimes, after: CpuTimes) -> float:
    """Part of the processors in use between two readings, 0 to 1."""
    total = after.total - before.total
    if total <= 0:
        raise MeasureError("no time between the two readings")
    return (after.busy - before.busy) / total


def parse_available_mib(meminfo: str) -> float:
    """Memory that programs can still use, from ``/proc/meminfo``."""
    for line in meminfo.splitlines():
        if line.startswith("MemAvailable:"):
            return float(line.split()[1]) / 1024.0
    raise MeasureError("unreadable /proc/meminfo")


def process_cpu_s(pids: Iterable[int], ticks_per_s: float) -> float:
    """Processor time used by a set of processes; ended ones count 0."""
    total = 0.0
    for pid in pids:
        try:
            text = Path(f"/proc/{pid}/stat").read_text(encoding="ascii")
        except OSError:
            continue
        fields = text.rsplit(")", 1)[1].split()
        total += (int(fields[11]) + int(fields[12])) / ticks_per_s
    return total
