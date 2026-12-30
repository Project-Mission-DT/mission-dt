"""Flies the campaign of X1b in sessions, and goes on after a stop.

Examples::

    python -m experiments.x1b.campaign new /mnt/d/Temp/mission-dt-x1b-main \
        --seed "0f 1e 2d ..."
    python -m experiments.x1b.campaign run /mnt/d/Temp/mission-dt-x1b-main
    python -m experiments.x1b.campaign report /mnt/d/Temp/mission-dt-x1b-main

It works like the campaign of X1 (``experiments.x1.campaign``), with one
difference: the folder of the campaign may be on a Windows disk. The
flights in the air are kept in memory, and each finished record is copied
to the folder and read back before it counts. Nothing is written on the
disk of WSL.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys
import time
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from experiments.x1.campaign import (
    ALL_DONE,
    CODE,
    ERROR,
    NOT_READY,
    REPORT,
    ROOT,
    BadRoundsError,
    Campaign,
    CampaignError,
    only_one,
)
from experiments.x1.rounds import Job
from mission_dt.bench.machine import git_state

from .blocks import write
from .plan import FULL, REHEARSAL, Size, flights_of, rehearsal_of
from .report import report_text

MEMORY = Path("/dev/shm")
NAME = "X1b"
REHEARSED = "rehearsal"
FREE_MEMORY_GIB = 1.0


class CampaignB(Campaign):
    """A campaign of X1b in its folder."""

    code = (*CODE, "experiments/x1b", "experiments/x1b/wind.csv")
    experiment = NAME

    def _read_plan(self) -> None:
        self.size = Size(**self.about["size"])
        seed = self.about["master_seed"]
        if self.about["purpose"] == REHEARSED:
            self.flights = rehearsal_of(seed)
        else:
            self.flights = flights_of(seed, self.size)
        self.air = air_folder(self.folder)
        self._made: dict[str, Mapping[str, Any]] = {}

    def _job(self, plan: Any) -> Job:
        made = write(plan)
        self._made[plan.id] = made.about
        return Job(
            *(plan.id, plan.seed, made.tracks),
            mission=made.mission,
            about=made.scenario_text(),
        )

    def _about_flight(self, plan: Any, job: Job) -> dict[str, Any]:
        about = super()._about_flight(plan, job)
        return {**about, "about": self._made.pop(plan.id)}

    def _take(self, source: Path, record: Path, digest: str) -> None:
        """Copy a record to the disk, and read it back."""
        draft = record.with_name(record.name + ".tmp")
        shutil.copyfile(source, draft)
        with draft.open("rb+") as file:
            os.fsync(file.fileno())
            if hashlib.file_digest(file, "sha256").hexdigest() != digest:
                raise OSError(f"the copy of {record.name} is damaged")
        draft.replace(record)

    def _report(self, results: Sequence[Mapping[str, Any]]) -> str:
        return report_text(self.about, self.flights, self.journal(), results)

    def _finish(self, copy_to: Path | None) -> None:
        super()._finish(None)
        self._pack(self.folder / "results.zip")

    def _check_disk(self, copy_to: Path | None) -> None:
        super()._check_disk(None)
        free = shutil.disk_usage(self.air.parent).free / 2**30
        if free < FREE_MEMORY_GIB:
            raise CampaignError(
                f"only {free:.1f} GiB free in {self.air.parent}, where the "
                "flights are kept while they are in the air"
            )


def air_folder(folder: Path) -> Path:
    """Where the flights of a campaign are kept while they last."""
    if not MEMORY.is_dir():
        return folder / "in-the-air"
    return MEMORY / f"in-the-air-{folder.resolve().name}"


def _new(args: argparse.Namespace) -> int:
    state = git_state(ROOT)
    if not args.rehearsal and (state["commit"] is None or state["dirty"]):
        raise CampaignError(
            "the campaign needs committed code, because its commit is the "
            "frozen plan (see git status)"
        )
    size = REHEARSAL if args.rehearsal else FULL
    purpose = REHEARSED if args.rehearsal else NAME
    CampaignB.create(args.folder, args.seed, size, purpose)
    campaign = CampaignB(args.folder)
    last = max(f.session for f in campaign.flights)
    print(
        f"{len(campaign.flights)} flights in {last} sessions, master seed "
        f"{campaign.about['master_seed']}, registered at "
        f"{campaign.about['created_utc']}"
    )
    return 0


def _run(args: argparse.Namespace) -> int:
    campaign = CampaignB(args.folder)
    lock = air_folder(args.folder).with_suffix(".lock")
    lock.mkdir(exist_ok=True)
    with only_one(lock):
        time.sleep(args.settle)
        return campaign.run_session()


def _report(args: argparse.Namespace) -> int:
    CampaignB(args.folder)._finish(None)
    print((args.folder / REPORT).read_text(encoding="utf-8"))
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """Create a campaign, fly its next session or report it."""
    parser = argparse.ArgumentParser(
        prog="python -m experiments.x1b.campaign",
        description="Fly the campaign of experiment X1b.",
    )
    commands = parser.add_subparsers(required=True)
    new = commands.add_parser("new", help="write the list of flights")
    new.add_argument("folder", type=Path)
    new.add_argument("--seed", required=True, help="32 hexadecimal digits")
    new.add_argument("--rehearsal", action="store_true")
    new.set_defaults(work=_new)
    run = commands.add_parser("run", help="fly the next session")
    run.add_argument("folder", type=Path)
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
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"error: {exc!r}", file=sys.stderr)
        return ERROR


__all__ = ["ALL_DONE", "CampaignB", "main"]

if __name__ == "__main__":
    sys.exit(main())
