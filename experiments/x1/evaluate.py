"""Judges the flights of X1 by every method, under every condition.

    python -m experiments.x1.evaluate run D:/Temp/mission-dt-x1-main out
    python -m experiments.x1.evaluate report out

``run`` reads the records and the results of a campaign and writes one
file for each flight, at once, so an interrupted run goes on from there.
``report`` reads those files only. The flights are judged side by side,
one process each: nothing here measures time that matters.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import sys
import tomllib
from collections.abc import Iterable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path
from typing import Any

from mission_dt.mission import parse_mission
from mission_dt.mission.objectives import vehicles_of
from mission_dt.monitor import FAILS
from mission_dt.monitor.methods import TWIN, monitor_of
from mission_dt.monitor.replay import (
    PartTruth,
    Score,
    Timeline,
    replay,
    score,
    truth_of,
    wrong_verdicts,
)
from mission_dt.record.reader import load_record
from mission_dt.record.received import received

from .conditions import (
    CONDITIONS,
    Condition,
    errors_of,
    link_of,
    mission_for,
    outages,
)
from .plan import CALIBRATION

ROOT = Path(__file__).resolve().parents[2]
CODE = ("experiments/x1", "mission_dt")
SPEEDS = ("level_rate_mps", "vertical_rate_mps")
WRONG_KEPT = 20
"""Most wrong verdicts described for one run; all of them are counted."""

Content = Mapping[str, Any]


def code_digest() -> str:
    """Digest of the code that judges, so that results do not mix."""
    total = hashlib.sha256()
    for part in CODE:
        for path in sorted((ROOT / part).rglob("*.py")):
            total.update(path.relative_to(ROOT).as_posix().encode())
            total.update(path.read_bytes().replace(b"\r\n", b"\n"))
    return total.hexdigest()[:16]


def read_json(path: Path) -> dict[str, Any]:
    """Read a compressed JSON file."""
    content: dict[str, Any] = json.loads(gzip.decompress(path.read_bytes()))
    return content


def write_json(path: Path, content: Mapping[str, Any]) -> None:
    """Write a compressed JSON file whole or not at all."""
    text = json.dumps(content, allow_nan=False).encode()
    draft = path.with_name(path.name + ".tmp")
    draft.write_bytes(gzip.compress(text, mtime=0))
    os.replace(draft, path)


def largest_speeds(contents: Iterable[Content]) -> dict[str, dict[str, float]]:
    """Largest speeds of the calibration flights, by class of vehicle."""
    largest = {
        "boat": dict.fromkeys(SPEEDS, 0.0),
        "quadcopter": dict.fromkeys(SPEEDS, 0.0),
    }
    for content in contents:
        if content["flight"]["block"] != CALIBRATION:
            continue
        for name, vehicle in content["result"]["vehicles"].items():
            seen = largest["boat" if "boat" in name else "quadcopter"]
            for key in SPEEDS:
                seen[key] = max(seen[key], float(vehicle["observed"][key]))
    return largest


def _group(timeline: Timeline, name: str, part: int) -> str:
    """Group of the first vehicle that a part is about."""
    formula = timeline.monitor.parts[name][part].formula
    return vehicles_of(formula)[0].partition("-")[0]


def _violations(
    timeline: Timeline, truth: Mapping[str, tuple[PartTruth, ...]]
) -> list[dict[str, Any]]:
    """Tell what the method said about each part that was broken."""
    found = []
    edges = timeline.edges
    for name, parts in truth.items():
        for i, part in enumerate(parts):
            if part.met is not False:
                continue
            line = timeline.parts[name][i]
            told = next(
                (edges[j + 1] for j, v in enumerate(line) if v - 1 == FAILS),
                None,
            )
            found.append(
                {
                    "objective": name,
                    "part": i,
                    "group": _group(timeline, name, i),
                    "from_s": round(part.broken[0][0], 3),
                    "seconds": round(
                        sum(min(e, edges[-1]) - s for s, e in part.broken), 3
                    ),
                    "told_s": told,
                    "final": timeline.monitor.parts[name][i].verdict,
                }
            )
    return found


def _reasons(timeline: Timeline) -> dict[str, float]:
    """Seconds in which the objectives were unknown, by reason."""
    total: dict[str, float] = {}
    for seconds in timeline.reasons.values():
        for reason, value in seconds.items():
            total[reason.name] = total.get(reason.name, 0.0) + value
    return total


def judge_flight(
    content: Content,
    record_path: Path,
    largest: Mapping[str, Mapping[str, float]],
    conditions: Sequence[Condition] = CONDITIONS,
) -> dict[str, Any]:
    """Judge one flight by every method under every condition."""
    record = load_record(record_path)
    declared = parse_mission(tomllib.loads(record.mission_text))
    truth = truth_of(declared, record.truth, record.t0)
    if truth is None:
        raise ValueError(f"{record_path.name}: the true state has a hole")
    seed = int(content["flight"]["seed"])
    runs = []
    for condition in conditions:
        messages = received(record, link_of(condition, content), seed)
        starts = (
            outages(content, condition.outage_s) if condition.outage_s else {}
        )
        windows = {
            group: (start, start + condition.outage_s)
            for group, start in starts.items()
        }
        mission = mission_for(condition, declared, largest)
        for method in condition.methods:
            timeline = replay(
                messages,
                mission,
                monitor_of(method, mission),
                record.t0,
                change=errors_of(condition, seed),
                reasons=method == TWIN,
            )
            wrong = wrong_verdicts(timeline, truth)
            whole = score(timeline, truth)
            inside = {
                name: asdict(_in_outage(timeline, truth, name, windows))
                for name in whole
            }
            runs.append(
                {
                    "condition": condition.name,
                    "method": method,
                    "messages": len(messages),
                    "wrong": len(wrong),
                    "wrong_first": wrong[:WRONG_KEPT],
                    "final": {
                        name: timeline.monitor.verdict(name) for name in whole
                    },
                    "whole": {n: asdict(s) for n, s in whole.items()},
                    "outage": inside,
                    "violations": _violations(timeline, truth),
                    "reasons": _reasons(timeline),
                    "alarm": sorted(timeline.monitor.doubtful),
                    "outages": windows,
                }
            )
    return {
        "flight": content["flight"],
        "groups": content["groups"],
        "truth": {
            name: all(p.met is not False for p in parts)
            for name, parts in truth.items()
        },
        "largest_speeds": largest,
        "code": code_digest(),
        "runs": runs,
    }


def _in_outage(
    timeline: Timeline,
    truth: Mapping[str, tuple[PartTruth, ...]],
    name: str,
    windows: Mapping[str, tuple[float, float]],
) -> Score:
    """Score of an objective during the outage of its own group.

    An objective of the whole mission counts during each of the outages.
    """
    group = name.partition("-")[0]
    spans = [windows[group]] if group in windows else list(windows.values())
    total = Score()
    only = {name: truth[name]}
    line = Timeline(
        timeline.edges, {name: timeline.parts[name]}, timeline.monitor
    )
    for start, end in _joined(spans):
        total.add(score(line, only, start, end)[name])
    return total


def _joined(spans: Iterable[tuple[float, float]]) -> list[tuple[float, float]]:
    joined: list[tuple[float, float]] = []
    for start, end in sorted(spans):
        if joined and start <= joined[-1][1]:
            joined[-1] = (joined[-1][0], max(joined[-1][1], end))
        else:
            joined.append((start, end))
    return joined


# --------------------------------------------------------------- command
def _one(job: tuple[Path, Path, Path, dict[str, dict[str, float]]]) -> str:
    result, record, target, largest = job
    name = target.name.removesuffix(".json.gz")
    try:
        judged = judge_flight(read_json(result), record, largest)
    except (ValueError, OSError) as exc:
        return f"{name} was not judged: {exc}"
    write_json(target, judged)
    return name


def run(campaign: Path, out: Path, jobs: int, only: str | None = None) -> int:
    """Judge every flight of a campaign that has no file yet."""
    results = sorted((campaign / "results").glob("*.json.gz"))
    if not results:
        print(f"no results in {campaign}", file=sys.stderr)
        return 2
    largest = largest_speeds(read_json(p) for p in results)
    out.mkdir(parents=True, exist_ok=True)
    digest, waiting = code_digest(), []
    for path in results:
        name = path.name.removesuffix(".json.gz")
        if only and not name.startswith(only):
            continue
        target = out / path.name
        if target.exists() and read_json(target)["code"] == digest:
            continue
        record = campaign / "records" / f"{name}.mcap"
        if not record.exists():
            print(f"{name}: the record is missing", file=sys.stderr)
            continue
        waiting.append((path, record, target, largest))
    print(f"{len(waiting)} flights to judge, {jobs} at a time", flush=True)
    with ProcessPoolExecutor(jobs, max_tasks_per_child=8) as pool:
        for i, name in enumerate(pool.map(_one, waiting), start=1):
            print(f"{i} of {len(waiting)}: {name}", flush=True)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    judge = commands.add_parser("run", help="judge the flights of a campaign")
    judge.add_argument("campaign", type=Path)
    judge.add_argument("out", type=Path)
    judge.add_argument("--jobs", type=int, default=max(1, _cpus() - 2))
    judge.add_argument("--only", help="flights whose name starts like this")
    show = commands.add_parser("report", help="summarize what was judged")
    show.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.command == "run":
        return run(args.campaign, args.out, args.jobs, args.only)
    from .findings import report

    print(report(read_json(p) for p in sorted(args.out.glob("*.json.gz"))))
    return 0


def _cpus() -> int:
    return os.cpu_count() or 1


if __name__ == "__main__":
    raise SystemExit(main())
