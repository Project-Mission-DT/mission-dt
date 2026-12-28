"""Judges the flights of X1 by every method, under every condition.

    python -m experiments.x1.evaluate calibrate D:/Temp/mission-dt-x1-main out
    python -m experiments.x1.evaluate run D:/Temp/mission-dt-x1-main out
    python -m experiments.x1.evaluate report out

``calibrate`` learns the confidence from the calibration flights, and
``run`` judges every flight with it. Both read the records and the results
of a campaign and write one file for each flight, at once, so an
interrupted run goes on from there. ``report`` reads those files only. The
flights are judged side by side, one process each: nothing here measures
time that matters.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import sys
import tomllib
from collections.abc import Callable, Iterable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from typing import Any

from mission_dt.mission import parse_mission
from mission_dt.mission.objectives import vehicles_of
from mission_dt.mission.spec import MissionSpec
from mission_dt.monitor import FAILS
from mission_dt.monitor.calibration import from_content, to_content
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
from mission_dt.record.reader import MissionRecord, load_record
from mission_dt.record.received import received

from .chances import (
    MAIN,
    Case,
    Learned,
    Watch,
    counts_of,
    join_deviations,
    learn,
    measure,
    models_of,
    score_cases,
    sensor_of,
)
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
    learned: Learned | None = None,
) -> dict[str, Any]:
    """Judge one flight by every method under every condition.

    With ``learned``, the unknown verdicts of the twin also get their
    confidence, and its errors are added up.
    """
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
        sensor = sensor_of(condition)
        for method in condition.methods:
            monitor, watch = monitor_of(method, mission), None
            if learned is not None and sensor and method == TWIN:
                models = models_of(condition, mission, learned, content)
                watch = Watch(monitor, models, truth)
            timeline = replay(
                messages,
                mission,
                monitor,
                record.t0,
                change=errors_of(condition, seed),
                reasons=method == TWIN,
                watch=watch,
            )
            chances = None
            if watch is not None:
                assert learned is not None
                assert sensor is not None
                watch.finish()
                chances = score_cases(watch.cases, learned, sensor)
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
                    "confidence": chances,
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


# --------------------------------------------------------------- learning
def cases_of(
    content: Content,
    record: MissionRecord,
    declared: MissionSpec,
    learned: Learned,
    conditions: Sequence[Condition] | None = None,
) -> dict[str, list[Case]]:
    """Read the confidence of one calibration flight, by position error.

    ``learned`` must come from other flights.
    """
    truth = truth_of(declared, record.truth, record.t0)
    if truth is None:
        raise ValueError("the true state has a hole")
    seed = int(content["flight"]["seed"])
    found: dict[str, list[Case]] = {}
    for condition in conditions or MAIN:
        sensor = sensor_of(condition)
        assert sensor is not None
        mission = mission_for(condition, declared, {})
        monitor = monitor_of(TWIN, mission)
        models = models_of(condition, mission, learned, content)
        watch = Watch(monitor, models, truth)
        replay(
            received(record, link_of(condition, content), seed),
            mission,
            monitor,
            record.t0,
            change=errors_of(condition, seed),
            watch=watch,
        )
        watch.finish()
        found.setdefault(sensor, []).extend(watch.cases)
    return found


# --------------------------------------------------------------- command
Job = tuple[Path, Path, Path]
"""Results, record and file to write."""


def _name(path: Path) -> str:
    return path.name.removesuffix(".json.gz")


def _opened(job: Job) -> tuple[Content, MissionRecord, MissionSpec]:
    record = load_record(job[1])
    declared = parse_mission(tomllib.loads(record.mission_text))
    return read_json(job[0]), record, declared


def _measure(job: Job) -> str:
    """Write the deviations of one calibration flight."""
    content, record, declared = _opened(job)
    # The limits play no part in the deviations, but their signals do.
    found = measure(content, record, mission_for(MAIN[0], declared, {}))
    write_json(
        job[2],
        {
            "code": code_digest(),
            "deviations": {k: to_content(d) for k, d in found.items()},
        },
    )
    return _name(job[2])


@lru_cache(maxsize=1)
def _all_deviations(folder: Path) -> Learned:
    parts = [
        {k: from_content(d) for k, d in read_json(path)["deviations"].items()}
        for path in sorted(folder.glob("*.json.gz"))
    ]
    return Learned(join_deviations(parts))


def _count(job: Job) -> str:
    """Write what the others say about one calibration flight."""
    content, record, declared = _opened(job)
    folder = job[2].parents[1] / "deviations"
    others = _all_deviations(folder).without(str(content["flight"]["id"]))
    cases = cases_of(content, record, declared, others)
    write_json(
        job[2],
        {
            "code": code_digest(),
            "counts": {k: counts_of(found) for k, found in cases.items()},
        },
    )
    return _name(job[2])


@lru_cache(maxsize=1)
def _learned(path: Path) -> Learned:
    return Learned.of(read_json(path))


def _judge(job: Job) -> str:
    """Write the verdicts of one flight.

    The calibration flights get no confidence: they taught it.
    """
    result = read_json(job[0])
    path = job[2].parent / LEARNED
    taught = result["flight"]["block"] == CALIBRATION
    write_json(
        job[2],
        judge_flight(
            result,
            job[1],
            read_json(job[2].parent / SPEEDS_FILE),
            learned=None if taught else _learned(path),
        ),
    )
    return _name(job[2])


def _guarded(task: tuple[Callable[[Job], str], Job]) -> str:
    work, job = task
    try:
        return work(job)
    except (ValueError, OSError) as exc:
        return f"{_name(job[2])} FAILED: {exc}"


def _each(
    work: Callable[[Job], str],
    campaign: Path,
    out: Path,
    jobs: int,
    only: str | None,
) -> int:
    """Do the work of every flight that has no file yet; count the bad."""
    out.mkdir(parents=True, exist_ok=True)
    digest, waiting, bad = code_digest(), [], 0
    for path in sorted((campaign / "results").glob("*.json.gz")):
        name, target = _name(path), out / path.name
        if only and not name.startswith(only):
            continue
        if target.exists() and read_json(target)["code"] == digest:
            continue
        record = campaign / "records" / f"{name}.mcap"
        if not record.exists():
            print(f"{name}: the record is missing", file=sys.stderr)
            bad += 1
            continue
        waiting.append((work, (path, record, target)))
    print(f"{len(waiting)} flights, {jobs} at a time", flush=True)
    with ProcessPoolExecutor(jobs, max_tasks_per_child=8) as pool:
        for i, name in enumerate(pool.map(_guarded, waiting), start=1):
            bad += "FAILED" in name
            print(f"{i} of {len(waiting)}: {name}", flush=True)
    return bad


LEARNED = "calibration/learned.json.gz"
SPEEDS_FILE = "calibration/speeds.json.gz"


def calibrate(campaign: Path, out: Path, jobs: int) -> int:
    """Learn the confidence from the calibration flights."""
    results = [
        content
        for path in sorted((campaign / "results").glob("*.json.gz"))
        if (content := read_json(path))["flight"]["block"] == CALIBRATION
    ]
    if not results:
        print(f"no calibration flight in {campaign}", file=sys.stderr)
        return 2
    folder = out / "calibration"
    steps = ((_measure, "deviations"), (_count, "counts"))
    for i, (work, name) in enumerate(steps, start=1):
        print(f"step {i} of {len(steps)}: {name}", flush=True)
        if _each(work, campaign, folder / name, jobs, "c-"):
            print("some calibration flights failed", file=sys.stderr)
            return 1
    counts: dict[str, dict[str, Any]] = {}
    for path in sorted((folder / "counts").glob("*.json.gz")):
        for sensor, found in read_json(path)["counts"].items():
            counts.setdefault(sensor, {})[_name(path)] = found
    learned = learn(_all_deviations(folder / "deviations").deviations, counts)
    write_json(out / SPEEDS_FILE, largest_speeds(results))
    write_json(out / LEARNED, {"code": code_digest(), **learned.to_content()})
    print(f"learned from {len(results)} calibration flights", flush=True)
    return 0


def run(campaign: Path, out: Path, jobs: int, only: str | None = None) -> int:
    """Judge every flight of a campaign that has no file yet."""
    if not any((campaign / "results").glob("*.json.gz")):
        print(f"no results in {campaign}", file=sys.stderr)
        return 2
    path = out / LEARNED
    if not path.exists() or read_json(path)["code"] != code_digest():
        print(
            "the confidence was not learned by this version of the code; "
            f"first: python -m experiments.x1.evaluate calibrate {campaign} "
            f"{out}",
            file=sys.stderr,
        )
        return 2
    return 1 if _each(_judge, campaign, out, jobs, only) else 0


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    learning = commands.add_parser(
        "calibrate", help="learn the confidence from the calibration flights"
    )
    judge = commands.add_parser("run", help="judge the flights of a campaign")
    for command in (learning, judge):
        command.add_argument("campaign", type=Path)
        command.add_argument("out", type=Path)
        command.add_argument("--jobs", type=int, default=max(1, _cpus() - 2))
    judge.add_argument("--only", help="flights whose name starts like this")
    show = commands.add_parser("report", help="summarize what was judged")
    show.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    if args.command == "calibrate":
        return calibrate(args.campaign, args.out, args.jobs)
    if args.command == "run":
        return run(args.campaign, args.out, args.jobs, args.only)
    from .findings import report

    print(report(read_json(p) for p in sorted(args.out.glob("*.json.gz"))))
    return 0


def _cpus() -> int:
    return os.cpu_count() or 1


if __name__ == "__main__":
    raise SystemExit(main())
