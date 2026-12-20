"""Command line of the experiment base.

Examples, from the repository root::

    python -m mission_dt.bench run experiments/specs/x0-e1.toml
    python -m mission_dt.bench run experiments/specs/x0-e1.toml --quick
    python -m mission_dt.bench report results/X0-E1/20261220T120000Z
    python -m mission_dt.bench check results/X0-E1/20261220T120000Z \
        --baseline results/X0-E1/20261219T090000Z

Official runs go to ``results/<experiment>/<run id>/``; quick runs go to
``results/scratch/``, which git ignores.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from . import report as rep
from . import runner
from .spec import SpecError, load_spec

DEFAULT_RESULTS = Path("results")


def _cmd_run(args: argparse.Namespace) -> int:
    status = 0
    for spec_path in args.specs:
        try:
            spec = load_spec(spec_path, quick=args.quick)
        except SpecError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        base = args.out or (
            DEFAULT_RESULTS / "scratch" if args.quick else DEFAULT_RESULTS
        )
        run_dir = (
            Path(args.resume)
            if args.resume
            else base / spec.id / runner.new_run_id()
        )
        runner.run(spec, run_dir, quick=args.quick)
        report = rep.write_report(run_dir)
        print(f"[{spec.id}] report: {run_dir / 'report.md'}")
        if report["limit_failures"] or report["counts"]["failed"]:
            status = 1
    return status


def _cmd_report(args: argparse.Namespace) -> int:
    report = rep.write_report(Path(args.run_dir))
    print(rep.render_markdown(report))
    return 0


def _cmd_check(args: argparse.Namespace) -> int:
    run_dir = Path(args.run_dir)
    report = rep.build_report(run_dir)
    failures = list(report["limit_failures"])
    if report["counts"]["failed"]:
        failures.append(f"{report['counts']['failed']} trials failed")
    if args.baseline:
        failures += rep.check_baseline(
            run_dir, Path(args.baseline), args.tolerance
        )
        for note in rep.package_differences(run_dir, Path(args.baseline)):
            print(f"NOTE: {note}")
    for f in failures:
        print(f"FAIL: {f}")
    if not failures:
        print(
            "PASS: all limits hold"
            + (" and no regression" if args.baseline else "")
        )
    return 1 if failures else 0


def build_parser() -> argparse.ArgumentParser:
    """Argument parser of ``python -m mission_dt.bench``."""
    parser = argparse.ArgumentParser(
        prog="python -m mission_dt.bench",
        description="Run and analyse Mission-DT experiments.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="run one or more specifications")
    p_run.add_argument("specs", nargs="+", help="TOML specification files")
    p_run.add_argument(
        "--quick",
        action="store_true",
        help="short smoke run with the [quick] overrides",
    )
    p_run.add_argument(
        "--out", type=Path, help="results folder (default: results/)"
    )
    p_run.add_argument(
        "--resume", help="continue an interrupted run in this folder"
    )
    p_run.set_defaults(func=_cmd_run)

    p_rep = sub.add_parser("report", help="write report.md and report.json")
    p_rep.add_argument("run_dir")
    p_rep.set_defaults(func=_cmd_report)

    p_chk = sub.add_parser(
        "check", help="check limits and, optionally, a baseline run"
    )
    p_chk.add_argument("run_dir")
    p_chk.add_argument("--baseline", help="earlier run to compare with")
    p_chk.add_argument(
        "--tolerance",
        type=float,
        default=0.2,
        help="allowed relative worsening of medians (default 0.2)",
    )
    p_chk.set_defaults(func=_cmd_check)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point; returns the process exit status."""
    args = build_parser().parse_args(argv)
    status: int = args.func(args)
    return status
