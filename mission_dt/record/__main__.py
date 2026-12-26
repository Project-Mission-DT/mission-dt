"""Shows what a record holds, and judges it.

Examples::

    python -m mission_dt.record mission.mcap
    python -m mission_dt.record mission.mcap --judge

With ``--judge`` it also applies the objectives of the mission file kept
in the record to the true state of the vehicles.
"""

from __future__ import annotations

import argparse
import itertools
import sys
import tomllib
from collections.abc import Mapping, Sequence
from pathlib import Path

from ..mission.judge import FRAME_S, Truth, judge
from ..mission.parse import MissionError, parse_mission
from .format import RecordError
from .reader import MissionRecord, load_record


def summary(record: MissionRecord) -> str:
    """Return the content of the record as plain text."""
    header = record.header
    state = "complete" if record.complete else "INTERRUPTED"
    lines = [
        f"Mission {header.mission_id} ({header.mission_digest}), "
        f"seed {header.seed}: {state}"
    ]
    for vehicle, about in header.vehicles.items():
        times = [state.t for state in record.truth[vehicle]]
        gap = max((b - a for a, b in itertools.pairwise(times)), default=0.0)
        span = times[-1] - times[0] if times else 0.0
        lines.append(
            f"  {vehicle} ({about.get('domain', '?')}): "
            f"telemetry {len(record.telemetry[vehicle])}, "
            f"commands {len(record.commands[vehicle])}, "
            f"true states {len(times)} in {span:.1f} s, "
            f"largest gap {gap * 1e3:.0f} ms"
        )
    names = [event["name"] for event in record.events]
    lines.append(f"Events: {', '.join(names) or 'none'}")
    return "\n".join(lines)


def judge_record(record: MissionRecord) -> dict[str, Truth]:
    """Judge a record with the mission file that it keeps."""
    if not record.mission_text:
        raise RecordError("the record has no mission file")
    mission = parse_mission(tomllib.loads(record.mission_text))
    if mission.digest != record.header.mission_digest:
        raise RecordError("the mission file is not the one in the header")
    return judge(mission, record.truth, record.t0)


def truth_text(truths: Mapping[str, Truth]) -> str:
    """Return the true verdicts as plain text."""
    lines = ["What really happened:"]
    for name, truth in truths.items():
        if truth.met is None:
            lines.append(f"  {name}: not settled, {truth.reason}")
            continue
        lines.append(f"  {name}: {'met' if truth.met else 'VIOLATED'}")
        for v in truth.violations:
            depth = "" if v.depth is None else f", depth {v.depth:.2f}"
            brief = ", shorter than a frame" if v.shorter_than_frame() else ""
            lines.append(
                f"    {', '.join(v.vehicles)}: {v.start_s:.3f} to "
                f"{v.end_s:.3f} s ({v.duration_s:.3f} s{brief}), "
                f"known at {v.known_s:.3f} s{depth}"
            )
    lines.append(f"Frame of the twin: {FRAME_S * 1e3:g} ms")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """Read one record and print its summary."""
    parser = argparse.ArgumentParser(
        prog="python -m mission_dt.record",
        description="Show what the record of a mission holds.",
    )
    parser.add_argument("record", type=Path, help="record file (.mcap)")
    parser.add_argument(
        "--judge",
        action="store_true",
        help="say which objectives were really met or violated",
    )
    args = parser.parse_args(argv)
    try:
        record = load_record(args.record)
        print(summary(record))
        if args.judge:
            print(truth_text(judge_record(record)))
    except (OSError, RecordError, MissionError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
