"""Flies the campaign of X1 in sessions, and goes on after a stop.

Examples::

    python -m experiments.x1.campaign new results/scratch/x1/main \
        --seed "0f 1e 2d ..."
    python -m experiments.x1.campaign run results/scratch/x1/main \
        --copy-to /mnt/d/Temp
    python -m experiments.x1.campaign report results/scratch/x1/main

``new`` writes the list of flights from the master seed. ``run`` flies one
session and ends; ``scripts/run_x1.ps1`` calls it again for the next one.
Each finished flight is written down at once, in ``flights.jsonl``. After a
power failure, ``run`` drops the flights that were in the air and goes on.

The first session has the calibration flights. When one of them goes past
the limits that the mission declares, the campaign stops there (decision
D165), because the limits must be right before the evaluation.
"""

from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import gzip
import hashlib
import json
import os
import shutil
import sys
import time
import zipfile
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from mission_dt.bench.machine import describe_machine, git_state
from mission_dt.sitl import RECORD

from .draw import master_seed
from .plan import CALIBRATION, FULL, REHEARSAL, Size, flights_of
from .report import report_text
from .rounds import ROOT, Job, Outcome, fly_round
from .scenario import scenario

CAMPAIGN = "campaign.json"
JOURNAL = "flights.jsonl"
SESSIONS = "sessions.jsonl"
RESULTS = "results"
RECORDS = "records"
AIR = "in-the-air"
REPORT = "report.md"
MESSAGES = "campaign.log"

OK = "ok"
AGAIN = "again"
FAILED = "failed"
GIVEN_UP = "given up"

SESSION_DONE = 0
ERROR = 1
OUTSIDE_LIMITS = 3
NOT_READY = 4
ALL_DONE = 10
"""Exit status; ``scripts/run_x1.ps1`` acts on them."""

ATTEMPTS = {FAILED: 3, AGAIN: 10}
"""A flight is given up after this many failures, or spoiled attempts.

A slow computer says nothing about the flight, so it gets more attempts.
"""

BAD_ROUNDS = 3
"""Rounds in a row without one usable flight that end the session."""

RECENT_ROUNDS = 5
SLOW_ROUNDS = 2
SLOW_SHARE = 0.1
"""When to fly fewer missions at a time (D181): in the last five rounds,
two or more had to be repeated in part, and so did more than 10% of their
flights. One short disturbance is not enough."""

FREE_GIB = 8.0
REAL_TIME_MIN = 0.99
GAP_MAX_MS = 100.0
FRAME_MS = 125.0
NO_TRUE_STATE = "no true state"
"""How the judge begins its reason when the record has a hole. Other
objectives without a verdict only needed the mission to last longer."""

CODE = (
    "configs/missions/x1.toml",
    "configs/sitl_boat.parm",
    "configs/sitl_copter.parm",
    "experiments/x1",
    "mission_dt",
)
"""What decides how a flight goes: it must not change half-way."""


class CampaignError(RuntimeError):
    """Raised when the campaign cannot go on, with what to do about it."""


class BadRoundsError(RuntimeError):
    """Raised when round after round is spoiled: a fresh start may help."""


def code_digest(root: Path = ROOT, code: Sequence[str] = CODE) -> str:
    """Identify the content of the files behind the flights."""
    digest = hashlib.sha256()
    for name in code:
        path = root / name
        files = [path] if path.is_file() else sorted(path.rglob("*.py"))
        for file in files:
            text = file.read_bytes().replace(b"\r\n", b"\n")
            where = file.relative_to(root).as_posix()
            digest.update(f"{where}\0{len(text)}\0".encode())
            digest.update(text)
    return digest.hexdigest()[:16]


def _now() -> str:
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _write(path: Path, text: str) -> None:
    """Write a whole file or nothing, also when the power fails."""
    draft = path.with_name(path.name + ".tmp")
    with draft.open("w", encoding="utf-8") as file:
        file.write(text)
        file.flush()
        os.fsync(file.fileno())
    draft.replace(path)


def read_journal(path: Path) -> list[dict[str, Any]]:
    """Lines of a journal; a last line cut by a power failure is dropped."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    lines = []
    for line in text.splitlines():
        try:
            item = json.loads(line)
        except ValueError:
            continue
        if isinstance(item, dict):
            lines.append(item)
    return lines


def append(path: Path, item: Mapping[str, Any]) -> None:
    """Add a line to a journal and wait until it is on the disk."""
    whole = not path.exists() or path.read_bytes()[-1:] in (b"", b"\n")
    with path.open("a", encoding="utf-8") as file:
        if not whole:  # the last line was cut
            file.write("\n")
        file.write(json.dumps(item, allow_nan=False) + "\n")
        file.flush()
        os.fsync(file.fileno())


def problems(result: Mapping[str, Any]) -> list[str]:
    """Reasons why the computer spoiled a flight (ADR 0010); none is good."""
    found = []
    vehicles = result["vehicles"].values()
    slowest = min(v["real_time_factor"] for v in vehicles)
    gap = max(v["largest_gap_ms"] for v in vehicles)
    if slowest < REAL_TIME_MIN:
        found.append(f"a simulator ran at {slowest:.3f} of real time")
    if gap > GAP_MAX_MS:
        found.append(f"{gap:.0f} ms without the true state")
    blind = sum(
        verdict["met"] is None
        and str(verdict["reason"]).startswith(NO_TRUE_STATE)
        for verdict in result["verdicts"].values()
    )
    if blind:
        found.append(f"{blind} objectives without the true state they need")
    if result["frame_p99_ms"] > FRAME_MS or result["overruns"]:
        found.append(f"{result['overruns']} late frames of the core")
    return found


def timing(result: Mapping[str, Any]) -> dict[str, float]:
    """Summarise how well the computer kept up with a flight."""
    vehicles = result["vehicles"].values()
    return {
        "real_time_min": min(v["real_time_factor"] for v in vehicles),
        "gap_max_ms": round(max(v["largest_gap_ms"] for v in vehicles), 1),
        "frame_p99_ms": round(result["frame_p99_ms"], 1),
        "late_frames": result["overruns"],
    }


def over_limits(result: Mapping[str, Any]) -> dict[str, dict[str, float]]:
    """Find the declared limits that vehicles went past, with the values."""
    return {
        name: {key: v["observed"][key] for key in v["over_limits"]}
        for name, v in result["vehicles"].items()
        if v["over_limits"]
    }


@dataclass(frozen=True)
class Progress:
    """What the journal says about the campaign."""

    attempts: Mapping[str, int]
    finished: frozenset[str]

    @staticmethod
    def of(journal: Sequence[Mapping[str, Any]]) -> Progress:
        """Count the attempts and the flights that need no other one."""
        attempts: dict[str, int] = {}
        finished = set()
        for line in journal:
            name = line["flight"]
            attempts[name] = attempts.get(name, 0) + 1
            if line["status"] in (OK, GIVEN_UP):
                finished.add(name)
        return Progress(attempts, frozenset(finished))


Fly = Callable[[Sequence[Job], Path], list[Outcome]]


class Campaign:
    """A campaign in its folder.

    Another experiment changes the plan, the jobs, the report or where the
    flights in the air are kept, and inherits the rest.
    """

    code: Sequence[str] = CODE
    experiment = "X1"

    def __init__(
        self,
        folder: Path,
        fly: Fly = fly_round,
        say: Callable[[str], None] | None = None,
    ) -> None:
        self.folder = folder
        self._fly = fly
        self._say = say or self._print
        try:
            text = (folder / CAMPAIGN).read_text(encoding="utf-8")
        except OSError as exc:
            raise CampaignError(f"no campaign in {folder}") from exc
        self.about = json.loads(text)
        self.air = folder / AIR
        self._read_plan()

    def _read_plan(self) -> None:
        """Set the size and the flights of the campaign."""
        self.size = Size(**self.about["size"])
        self.flights: Sequence[Any] = flights_of(
            self.about["master_seed"], self.size
        )

    @classmethod
    def create(cls, folder: Path, seed: str, size: Any, purpose: str) -> None:
        """Write a new campaign; an existing one is never replaced."""
        if (folder / CAMPAIGN).exists():
            raise CampaignError(f"there is already a campaign in {folder}")
        folder.mkdir(parents=True, exist_ok=True)
        about = {
            "purpose": purpose,
            "master_seed": master_seed(seed),
            "created_utc": _now(),
            "size": asdict(size),
            "code": git_state(ROOT),
            "code_digest": code_digest(code=cls.code),
            "machine": describe_machine(),
        }
        _write(folder / CAMPAIGN, json.dumps(about, indent=1) + "\n")

    # --------------------------------------------------------- the state
    def _print(self, message: str) -> None:
        line = f"{_now()} {message}"
        print(line, flush=True)
        with (self.folder / MESSAGES).open("a", encoding="utf-8") as file:
            file.write(line + "\n")

    def journal(self) -> list[dict[str, Any]]:
        """Every attempt so far."""
        return read_journal(self.folder / JOURNAL)

    def result(self, name: str) -> dict[str, Any]:
        """Read the stored result of a flight."""
        path = self.folder / RESULTS / f"{name}.json.gz"
        with gzip.open(path, "rt", encoding="utf-8") as file:
            return dict(json.load(file))

    def next_session(self) -> int | None:
        """First session with flights to fly."""
        done = Progress.of(self.journal()).finished
        return min(
            (f.session for f in self.flights if f.id not in done),
            default=None,
        )

    def together(self) -> int:
        """Missions in the next round: fewer on a slow computer (D181).

        Once lowered, the number stays low until the end of the campaign.
        """
        journal = self.journal()
        fewer = self.size.together_slow
        if any(line["together"] == fewer for line in journal):
            return fewer
        rounds = sorted({line["round"] for line in journal})[-RECENT_ROUNDS:]
        recent = [line for line in journal if line["round"] in rounds]
        slow = [line for line in recent if line.get("spoiled")]
        too_slow = len(
            {line["round"] for line in slow}
        ) >= SLOW_ROUNDS and len(slow) > SLOW_SHARE * len(recent)
        return fewer if too_slow else self.size.together

    # -------------------------------------------------------- one session
    def run_session(self, copy_to: Path | None = None) -> int:
        """Fly the next session; returns the exit status."""
        self._check_code()
        self._clear_interrupted()
        self._store(copy_to)
        if self._stopped_by_limits():
            return OUTSIDE_LIMITS
        session = self.next_session()
        if session is None:
            self._finish(copy_to)
            return ALL_DONE
        last = max(f.session for f in self.flights)
        self._check_disk(copy_to)
        self._say(
            f"session {session} of {last}: starts, {self.together()} "
            "missions at a time"
        )
        started = _now()
        try:
            self._fly_session(session)
        except BadRoundsError:
            self._finish(copy_to)  # what is known helps to find the cause
            raise
        append(
            self.folder / SESSIONS,
            {
                "session": session,
                "started_utc": started,
                "ended_utc": _now(),
            },
        )
        self._say(f"session {session} of {last}: done")
        self._finish(copy_to)
        if self._stopped_by_limits():
            return OUTSIDE_LIMITS
        return SESSION_DONE if self.next_session() else ALL_DONE

    def _fly_session(self, session: int) -> None:
        plans = [f for f in self.flights if f.session == session]
        bad_rounds = 0
        together = self.together()
        while True:
            progress = Progress.of(self.journal())
            waiting = [f for f in plans if f.id not in progress.finished]
            if not waiting:
                return
            # a flight to repeat goes to the end of the queue
            waiting.sort(key=lambda f: progress.attempts.get(f.id, 0))
            usable = self._round(waiting[:together], progress, together)
            bad_rounds = 0 if usable else bad_rounds + 1
            self._tell(session)
            before, together = together, self.together()
            if together != before:
                self._say(
                    f"the computer falls behind: {together} missions at a "
                    f"time from now on, instead of {before}"
                )
            if bad_rounds >= BAD_ROUNDS:
                raise BadRoundsError(
                    f"no usable flight in {BAD_ROUNDS} rounds in a row; the "
                    f"reasons are in {self.folder / JOURNAL}"
                )

    def _round(
        self, plans: Sequence[Any], progress: Progress, together: int
    ) -> int:
        """Fly one round, write it down and count the usable flights."""
        air = self.air
        journal = self.journal()
        number = 1 + max((line["round"] for line in journal), default=0)
        jobs = [self._job(plan) for plan in plans]
        outcomes = self._fly(jobs, air)
        usable = 0
        for plan, job, outcome in zip(plans, jobs, outcomes, strict=True):
            attempt = progress.attempts.get(plan.id, 0) + 1
            why = (
                problems(outcome.result)
                if outcome.result is not None
                else [outcome.error]
            )
            line = {
                "flight": plan.id,
                "attempt": attempt,
                "status": OK,
                "why": why,
                "round": number,
                "together": together,
                "ended_utc": _now(),
            }
            if outcome.result is not None:
                line["timing"] = timing(outcome.result)
            if outcome.result is not None and not why:
                usable += 1
                self._keep(plan, job, outcome.result, air / plan.id)
                line["over_limits"] = over_limits(outcome.result)
            else:
                status = FAILED if outcome.result is None else AGAIN
                line["spoiled"] = status == AGAIN
                line["status"] = status
                self._say(f"{plan.id}, attempt {attempt}: {'; '.join(why)}")
                same = sum(
                    old["flight"] == plan.id and old["status"] == status
                    for old in journal
                )
                if same + 1 >= ATTEMPTS[status]:
                    line["status"] = GIVEN_UP
            append(self.folder / JOURNAL, line)
        shutil.rmtree(air)
        return usable

    def _job(self, plan: Any) -> Job:
        """Write one flight of the plan."""
        return Job(plan.id, plan.seed, scenario(plan.seed, plan.kinds))

    def _about_flight(self, plan: Any, job: Job) -> dict[str, Any]:
        """Say what the plan of a flight was, for its result."""
        return {
            "flight": asdict(plan),
            "groups": job.scenario.groups,
            "conditions": job.scenario.conditions,
        }

    def _take(self, source: Path, record: Path, digest: str) -> None:
        """Put a finished record in its place."""
        source.replace(record)

    def _keep(
        self,
        plan: Any,
        job: Job,
        result: Mapping[str, Any],
        folder: Path,
    ) -> None:
        """Move the record and write the result of a usable flight."""
        for name in (RESULTS, RECORDS):
            (self.folder / name).mkdir(exist_ok=True)
        record = self.folder / RECORDS / f"{plan.id}.mcap"
        with (folder / RECORD).open("rb") as file:
            os.fsync(file.fileno())
            digest = hashlib.file_digest(file, "sha256").hexdigest()
        self._take(folder / RECORD, record, digest)
        content = {
            **self._about_flight(plan, job),
            "record_sha256": digest,
            "result": result,
        }
        path = self.folder / RESULTS / f"{plan.id}.json.gz"
        draft = path.with_name(path.name + ".tmp")
        with draft.open("wb") as raw:
            text = json.dumps(content, allow_nan=False).encode()
            raw.write(gzip.compress(text, mtime=0))
            raw.flush()
            os.fsync(raw.fileno())
        draft.replace(path)

    def _tell(self, session: int) -> None:
        done = Progress.of(self.journal()).finished
        plans = [f for f in self.flights if f.session == session]
        here = sum(f.id in done for f in plans)
        self._say(
            f"session {session}: {here} of {len(plans)} flights; "
            f"{len(done)} of {len(self.flights)} in all"
        )

    # ----------------------------------------------- around the sessions
    def _check_code(self) -> None:
        if code_digest(code=self.code) != self.about["code_digest"]:
            raise CampaignError(
                f"the code or the mission of {self.experiment} changed since "
                "the campaign began; go back to commit "
                f"{self.about['code'].get('commit')} to go on with it"
            )

    def _check_disk(self, copy_to: Path | None) -> None:
        for path in (self.folder, copy_to):
            if path is None:
                continue
            free = shutil.disk_usage(path).free / 2**30
            if free < FREE_GIB:
                raise CampaignError(
                    f"only {free:.1f} GiB free in {path}; free "
                    f"{FREE_GIB:g} GiB or more and start again"
                )

    def _clear_interrupted(self) -> None:
        """Drop what was in the air when the campaign was interrupted."""
        air = self.air
        if air.exists():
            names = ", ".join(sorted(p.name for p in air.iterdir()))
            self._say(f"interrupted flights, to be flown again: {names}")
            shutil.rmtree(air)

    def _stopped_by_limits(self) -> bool:
        """Tell whether a calibration flight went past a limit (D165)."""
        blocks = {f.id: f.block for f in self.flights}
        past = {
            line["flight"]: line["over_limits"]
            for line in self.journal()
            if line.get("over_limits")
            and blocks[line["flight"]] == CALIBRATION
        }
        if not past:
            return False
        for name, vehicles in past.items():
            self._say(f"{name} went past the declared limits: {vehicles}")
        self._say(
            "the evaluation does not start: the limits of the mission must "
            "be decided first"
        )
        return True

    def _finish(self, copy_to: Path | None) -> None:
        """Update the report and copy what is new."""
        done = Progress.of(self.journal()).finished
        results = [
            self.result(f.id)
            for f in self.flights
            if f.id in done
            and (self.folder / RESULTS / f"{f.id}.json.gz").exists()
        ]
        _write(self.folder / REPORT, self._report(results))
        self._store(copy_to)

    def _report(self, results: Sequence[Mapping[str, Any]]) -> str:
        """Write the report from the results so far."""
        return report_text(self.about, self.flights, self.journal(), results)

    def _store(self, copy_to: Path | None) -> None:
        """Move the records to the folder given and pack the results.

        A record leaves the campaign folder only after its copy was read
        back and found equal. A problem here never stops the flights.
        """
        if copy_to is None:
            return
        target = copy_to / f"mission-dt-x1-{self.folder.name}"
        try:
            (target / RECORDS).mkdir(parents=True, exist_ok=True)
            for source in sorted((self.folder / RECORDS).glob("*.mcap")):
                self._move(source, target / RECORDS / source.name)
            self._pack(target / "results.zip")
        except OSError as exc:
            self._say(f"warning: not everything was copied: {exc}")

    def _move(self, source: Path, copy: Path) -> None:
        path = self.folder / RESULTS / f"{source.name[:-5]}.json.gz"
        if not path.exists():  # interrupted before its result was written
            source.unlink()
            return
        digest = self.result(source.name[:-5])["record_sha256"]
        draft = copy.with_name(copy.name + ".tmp")
        shutil.copyfile(source, draft)
        with draft.open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != digest:
                raise OSError(f"the copy of {source.name} is damaged")
        draft.replace(copy)
        source.unlink()

    def _pack(self, path: Path) -> None:
        draft = path.with_name(path.name + ".tmp")
        with zipfile.ZipFile(draft, "w", zipfile.ZIP_DEFLATED) as archive:
            for name in (CAMPAIGN, JOURNAL, SESSIONS, REPORT, MESSAGES):
                if (self.folder / name).exists():
                    archive.write(self.folder / name, name)
            for file in sorted((self.folder / RESULTS).glob("*.json.gz")):
                archive.write(file, f"{RESULTS}/{file.name}")
        draft.replace(path)


@contextmanager
def only_one(folder: Path) -> Iterator[None]:
    """Refuse a second program on the same campaign.

    ``folder`` must be on a disk of Linux: a Windows disk seen from WSL
    does not keep the lock.
    """
    with (folder / "lock").open("w", encoding="ascii") as file:
        try:
            fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise CampaignError(
                "this campaign is already running in another window"
            ) from exc
        yield


def _new(args: argparse.Namespace) -> int:
    size = REHEARSAL if args.rehearsal else FULL
    state = git_state(ROOT)
    if not args.rehearsal and (state["commit"] is None or state["dirty"]):
        raise CampaignError(
            "the campaign needs committed code, because its commit is the "
            "frozen plan (see git status)"
        )
    purpose = "rehearsal" if args.rehearsal else "X1"
    Campaign.create(args.folder, args.seed, size, purpose)
    campaign = Campaign(args.folder)
    last = max(f.session for f in campaign.flights)
    print(
        f"{len(campaign.flights)} flights in {last} sessions, master seed "
        f"{campaign.about['master_seed']}, registered at "
        f"{campaign.about['created_utc']}"
    )
    return 0


def _run(args: argparse.Namespace) -> int:
    campaign = Campaign(args.folder)
    if args.copy_to is not None and not args.copy_to.is_dir():
        raise CampaignError(f"no folder {args.copy_to}")
    with only_one(args.folder):
        time.sleep(args.settle)
        return campaign.run_session(args.copy_to)


def _report(args: argparse.Namespace) -> int:
    campaign = Campaign(args.folder)
    campaign._finish(None)
    print((args.folder / REPORT).read_text(encoding="utf-8"))
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Create a campaign, fly its next session or report it."""
    parser = argparse.ArgumentParser(
        prog="python -m experiments.x1.campaign",
        description="Fly the campaign of experiment X1.",
    )
    commands = parser.add_subparsers(required=True)
    new = commands.add_parser("new", help="write the list of flights")
    new.add_argument("folder", type=Path)
    new.add_argument("--seed", required=True, help="32 hexadecimal digits")
    new.add_argument("--rehearsal", action="store_true")
    new.set_defaults(work=_new)
    run = commands.add_parser("run", help="fly the next session")
    run.add_argument("folder", type=Path)
    run.add_argument("--copy-to", type=Path, help="folder for the records")
    run.add_argument(
        "--settle", type=float, default=0.0, help="seconds to wait first"
    )
    run.set_defaults(work=_run)
    report = commands.add_parser("report", help="write and show the report")
    report.add_argument("folder", type=Path)
    report.set_defaults(work=_report)
    args = parser.parse_args(argv)
    try:
        return int(args.work(args))
    except CampaignError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return NOT_READY
    except BadRoundsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return ERROR
    except (OSError, ValueError) as exc:
        print(f"error: {exc!r}", file=sys.stderr)
        return ERROR


if __name__ == "__main__":
    sys.exit(main())
