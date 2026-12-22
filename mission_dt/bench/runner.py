"""Plans and runs the trials of an experiment specification.

Every trial is one call of the trial function named in the specification,
``function(params, method, seed) -> TrialOutput``, where ``params`` are
the fixed parameters overlaid with the configuration's factor levels.

Order of execution: calibration seeds first, then evaluation seeds; for
each seed, every configuration; for each configuration, every method.
Running all methods on the same seed back to back keeps slow drifts of
the machine out of the paired differences.

A run directory holds ``manifest.json`` (specification, machine, package
versions, commit), ``trials.jsonl`` (one record per trial) and ``raw/``
(large per-trial data: ``<number>.json`` and the trial's text files,
``<number>-<name>``). An interrupted run resumes: trials already
recorded are skipped.
"""

from __future__ import annotations

import datetime as dt
import importlib
import json
import re
import time
import traceback
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, cast

from . import machine
from .records import (
    ROLE_CALIBRATION,
    ROLE_EVALUATION,
    STATUS_EXCLUDED,
    STATUS_FAILED,
    STATUS_OK,
    TrialOutput,
    TrialRecord,
    append_record,
    check_metrics,
    config_key,
    read_records,
)
from .spec import ExperimentSpec

MANIFEST = "manifest.json"
TRIALS = "trials.jsonl"
RAW_DIR = "raw"
FILE_NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*")


class TrialFunction(Protocol):
    """Signature of the function that runs one trial."""

    def __call__(
        self, params: Mapping[str, Any], method: str, seed: int
    ) -> TrialOutput:
        """Run one trial and return its metrics."""
        ...


@dataclass(frozen=True)
class PlannedTrial:
    """One trial to run: configuration, method, seed and role."""

    config: Mapping[str, Any]
    method: str
    seed: int
    role: str

    @property
    def key(self) -> tuple[str, str, int, str]:
        """Same identity as :attr:`TrialRecord.key`."""
        return (config_key(self.config), self.method, self.seed, self.role)


def plan(spec: ExperimentSpec) -> list[PlannedTrial]:
    """All trials of a specification, in execution order."""
    trials = []
    roles = (
        (ROLE_CALIBRATION, spec.calibration_seeds),
        (ROLE_EVALUATION, spec.evaluation_seeds),
    )
    configs = spec.configurations()
    for role, seeds in roles:
        for seed in seeds:
            for config in configs:
                for method in spec.methods:
                    trials.append(PlannedTrial(config, method, seed, role))
    return trials


def load_trial_function(ref: str) -> TrialFunction:
    """Import ``module:function`` and return the function."""
    module_name, func_name = ref.split(":")
    module = importlib.import_module(module_name)
    func = getattr(module, func_name, None)
    if not callable(func):
        raise ValueError(f"{ref} is not a callable trial function")
    return cast(TrialFunction, func)


def new_run_id(now: dt.datetime | None = None) -> str:
    """Run identifier from the UTC time, e.g. ``20261219T231500Z``."""
    now = now or dt.datetime.now(dt.UTC)
    return now.strftime("%Y%m%dT%H%M%SZ")


def _utc_now() -> str:
    return dt.datetime.now(dt.UTC).isoformat(timespec="seconds")


def write_manifest(
    run_dir: Path, spec: ExperimentSpec, run_id: str, quick: bool
) -> None:
    """Write ``manifest.json`` unless the run directory already has one."""
    path = run_dir / MANIFEST
    if path.exists():
        return
    manifest = {
        "experiment": spec.id,
        "title": spec.title,
        "question": spec.question,
        "run_id": run_id,
        "quick": quick,
        "created_utc": _utc_now(),
        "specification_file": spec.source,
        "specification": spec.raw,
        "machine": machine.describe_machine(),
        "packages": machine.installed_packages(),
        "code": machine.git_state(),
    }
    path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True, default=str) + "\n",
        encoding="utf-8",
    )


def run(
    spec: ExperimentSpec,
    run_dir: Path,
    trial_function: TrialFunction | None = None,
    quick: bool = False,
    progress: Callable[[str], None] | None = print,
    sleep: Callable[[float], None] = time.sleep,
) -> Path:
    """Run every planned trial not yet recorded in ``run_dir``.

    A trial that raises is recorded as failed, with the last lines of its
    traceback, and the run goes on. Returns the run directory.
    """
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / RAW_DIR).mkdir(exist_ok=True)
    run_id = run_dir.name
    write_manifest(run_dir, spec, run_id, quick)
    func = trial_function or load_trial_function(spec.trial)
    trials_path = run_dir / TRIALS
    done = {r.key for r in read_records(trials_path)}
    number = len(read_records(trials_path))
    planned = plan(spec)
    pending = [t for t in planned if t.key not in done]
    say = progress or (lambda _msg: None)
    say(
        f"[{spec.id}] {len(planned)} trials planned, "
        f"{len(planned) - len(pending)} already done"
    )
    for i, trial in enumerate(pending):
        if i > 0 and spec.pause_s > 0:
            sleep(spec.pause_s)
        number += 1
        say(
            f"[{spec.id}] trial {number}/{len(planned)}: "
            f"{trial.role} seed={trial.seed} method={trial.method} "
            f"config={dict(trial.config)}"
        )
        record = _run_one(spec, run_id, number, trial, func, run_dir)
        append_record(trials_path, record)
        say(f"[{spec.id}]   -> {record.status}")
    return run_dir


def _run_one(
    spec: ExperimentSpec,
    run_id: str,
    number: int,
    trial: PlannedTrial,
    func: TrialFunction,
    run_dir: Path,
) -> TrialRecord:
    params = spec.trial_parameters(trial.config)
    started = _utc_now()
    t0 = time.monotonic()
    status, metrics, exclusion, error = STATUS_OK, {}, None, None
    notes: Mapping[str, Any] = {}
    try:
        out = func(params, trial.method, trial.seed)
        if not isinstance(out, TrialOutput):
            raise TypeError("a trial function must return a TrialOutput")
        check_metrics(out.metrics, spec.metric_names)
        metrics = {k: float(v) for k, v in out.metrics.items()}
        notes = dict(out.notes)
        if out.exclusion:
            status, exclusion = STATUS_EXCLUDED, out.exclusion
        if out.raw is not None:
            raw_path = run_dir / RAW_DIR / f"{number:05d}.json"
            raw_path.write_text(
                json.dumps(out.raw, default=str), encoding="utf-8"
            )
        for name, text in out.files.items():
            if not FILE_NAME.fullmatch(name):
                raise ValueError(f"invalid trial file name: {name!r}")
            file_path = run_dir / RAW_DIR / f"{number:05d}-{name}"
            file_path.write_text(text, encoding="utf-8", newline="")
    except Exception as exc:  # recorded, the run goes on
        status = STATUS_FAILED
        tail = traceback.format_exception(exc)[-3:]
        error = "".join(tail).strip()
        metrics = {}
    return TrialRecord(
        number=number,
        experiment=spec.id,
        run_id=run_id,
        config=dict(trial.config),
        method=trial.method,
        seed=trial.seed,
        role=trial.role,
        status=status,
        metrics=metrics,
        started_utc=started,
        duration_s=round(time.monotonic() - t0, 3),
        exclusion=exclusion,
        error=error,
        notes=notes,
    )
