"""Trial outputs and trial records.

A trial function returns a :class:`TrialOutput`; the runner turns it into
a :class:`TrialRecord` and appends it, as one JSON line, to
``trials.jsonl`` in the run directory. Large per-trial data (raw samples)
goes to ``raw/<trial number>.json``, and text files of a trial (such as
the link record ``links.csv``) to ``raw/<trial number>-<name>``; both stay
out of the statistics.
"""

from __future__ import annotations

import json
import math
from collections.abc import Iterator, Mapping
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

STATUS_OK = "ok"
STATUS_FAILED = "failed"
STATUS_EXCLUDED = "excluded"
ROLE_EVALUATION = "evaluation"
ROLE_CALIBRATION = "calibration"


@dataclass(frozen=True)
class TrialOutput:
    """What a trial function returns.

    ``metrics`` holds one finite number per declared metric. ``exclusion``
    names the pre-declared rule that excludes the trial (None: included).
    ``raw`` holds large data saved beside the record. ``files`` maps file
    names (letters, digits, ``.``, ``_`` and ``-``) to text saved beside
    the record, such as the link record of package P1.
    """

    metrics: Mapping[str, float]
    raw: Mapping[str, Any] | None = None
    exclusion: str | None = None
    notes: Mapping[str, Any] = field(default_factory=dict)
    files: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class TrialRecord:
    """One executed trial, as stored in ``trials.jsonl``."""

    number: int
    experiment: str
    run_id: str
    config: Mapping[str, Any]
    method: str
    seed: int
    role: str
    status: str
    metrics: Mapping[str, float]
    started_utc: str
    duration_s: float
    exclusion: str | None = None
    error: str | None = None
    notes: Mapping[str, Any] = field(default_factory=dict)

    @property
    def key(self) -> tuple[str, str, int, str]:
        """Identity of the trial: configuration, method, seed and role."""
        return (config_key(self.config), self.method, self.seed, self.role)

    def to_json(self) -> str:
        """Serialise the record as one JSON line."""
        return json.dumps(asdict(self), sort_keys=True, allow_nan=False)

    @staticmethod
    def from_json(line: str) -> TrialRecord:
        """Parse one line of ``trials.jsonl``."""
        d = json.loads(line)
        return TrialRecord(
            number=int(d["number"]),
            experiment=str(d["experiment"]),
            run_id=str(d["run_id"]),
            config=dict(d["config"]),
            method=str(d["method"]),
            seed=int(d["seed"]),
            role=str(d["role"]),
            status=str(d["status"]),
            metrics={k: float(v) for k, v in d["metrics"].items()},
            started_utc=str(d["started_utc"]),
            duration_s=float(d["duration_s"]),
            exclusion=d.get("exclusion"),
            error=d.get("error"),
            notes=dict(d.get("notes", {})),
        )


def config_key(config: Mapping[str, Any]) -> str:
    """Stable text key of a configuration, independent of key order."""
    return json.dumps(dict(config), sort_keys=True)


def check_metrics(
    metrics: Mapping[str, float], declared: tuple[str, ...]
) -> None:
    """Raise ValueError unless ``metrics`` has exactly the declared names.

    Every value must be a finite number.
    """
    missing = [m for m in declared if m not in metrics]
    extra = [m for m in metrics if m not in declared]
    if missing or extra:
        raise ValueError(
            f"trial metrics differ from the specification: "
            f"missing {missing}, undeclared {extra}"
        )
    for name, value in metrics.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"metric {name} is not a number: {value!r}")
        if not math.isfinite(float(value)):
            raise ValueError(f"metric {name} is not finite: {value!r}")


def append_record(path: Path, record: TrialRecord) -> None:
    """Append one record to a JSON-lines file."""
    with path.open("a", encoding="utf-8") as f:
        f.write(record.to_json() + "\n")


def read_records(path: Path) -> list[TrialRecord]:
    """Read every record of a JSON-lines file (an absent file is empty)."""
    if not path.exists():
        return []
    return list(_iter_records(path))


def _iter_records(path: Path) -> Iterator[TrialRecord]:
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield TrialRecord.from_json(line)
