"""Experiment specifications read from TOML files.

A specification declares, before any trial runs, everything the analysis
depends on: the factors and their levels, the methods compared, the
evaluation and calibration seeds (kept apart), the metrics with their
pass limits, the paired comparisons and the analysis rules. See
``experiments/specs/`` for examples and ``doc/adr/0004`` for the design.
"""

from __future__ import annotations

import copy
import itertools
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..link import LinkConfigError, parse_link_config

BETTER_VALUES = ("lower", "higher", "none")
LIMIT_KINDS = ("max", "min")
STATISTICS = ("median", "mean")


class SpecError(ValueError):
    """Raised when a specification file is missing a field or is invalid."""


@dataclass(frozen=True)
class Metric:
    """A scalar metric that every trial of the experiment reports.

    ``limit`` is an optional pass threshold: with ``limit_kind == "max"``
    every evaluation trial must report a value <= limit, with ``"min"`` a
    value >= limit. ``floor`` is the smallest worsening, in the metric's
    unit, that the baseline check counts as a regression; smaller changes
    are below what the measurement can tell apart.
    """

    name: str
    unit: str = ""
    better: str = "lower"
    limit: float | None = None
    limit_kind: str = "max"
    description: str = ""
    floor: float = 0.0


@dataclass(frozen=True)
class Comparison:
    """A paired comparison of two methods on one metric.

    The difference is ``method_a - method_b`` on the same configuration
    and the same seed; ``statistic`` summarises the differences.
    """

    method_a: str
    method_b: str
    metric: str
    statistic: str = "median"


@dataclass(frozen=True)
class ExperimentSpec:
    """A complete, validated experiment specification."""

    id: str
    title: str
    question: str
    trial: str
    parameters: Mapping[str, Any]
    factors: Mapping[str, tuple[Any, ...]]
    methods: tuple[str, ...]
    evaluation_seeds: tuple[int, ...]
    calibration_seeds: tuple[int, ...]
    metrics: tuple[Metric, ...]
    comparisons: tuple[Comparison, ...] = ()
    rules: tuple[str, ...] = ()
    bootstrap_resamples: int = 10_000
    confidence: float = 0.95
    pause_s: float = 0.0
    source: str = ""
    raw: Mapping[str, Any] = field(default_factory=dict)

    @property
    def metric_names(self) -> tuple[str, ...]:
        """Names of the declared metrics, in declaration order."""
        return tuple(m.name for m in self.metrics)

    def metric(self, name: str) -> Metric:
        """Return the declared metric called ``name``."""
        for m in self.metrics:
            if m.name == name:
                return m
        raise KeyError(name)

    def configurations(self) -> list[dict[str, Any]]:
        """List every configuration (product of the factor levels)."""
        names = list(self.factors)
        levels = [self.factors[n] for n in names]
        return [
            dict(zip(names, combo, strict=True))
            for combo in itertools.product(*levels)
        ]

    def trial_parameters(self, config: Mapping[str, Any]) -> dict[str, Any]:
        """Overlay the fixed parameters with one configuration's levels."""
        params = dict(self.parameters)
        params.update(config)
        return params


def load_spec(path: str | Path, quick: bool = False) -> ExperimentSpec:
    """Read and validate a specification file.

    With ``quick=True`` the ``[quick]`` table of the file overrides the
    parameters, factors and seeds, for short smoke runs.
    """
    path = Path(path)
    try:
        with path.open("rb") as f:
            data = tomllib.load(f)
    except OSError as exc:
        raise SpecError(f"cannot read {path}: {exc}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise SpecError(f"{path} is not valid TOML: {exc}") from exc
    if quick:
        data = apply_quick(data)
    return parse_spec(data, source=str(path))


def apply_quick(data: Mapping[str, Any]) -> dict[str, Any]:
    """Return a copy of ``data`` with the ``[quick]`` overrides applied."""
    merged = copy.deepcopy(dict(data))
    quick = data.get("quick", {})
    if not isinstance(quick, Mapping):
        raise SpecError("[quick] must be a table")
    for section in ("parameters", "factors", "seeds", "execution"):
        override = quick.get(section)
        if override is None:
            continue
        if not isinstance(override, Mapping):
            raise SpecError(f"[quick.{section}] must be a table")
        base = dict(merged.get(section, {}))
        base.update(override)
        merged[section] = base
    return merged


def parse_spec(data: Mapping[str, Any], source: str = "") -> ExperimentSpec:
    """Build an :class:`ExperimentSpec` from parsed TOML data."""
    exp = _table(data, "experiment")
    exp_id = _text(exp, "id", "experiment")
    trial = _text(exp, "trial", "experiment")
    if trial.count(":") != 1 or not all(trial.split(":")):
        raise SpecError("experiment.trial must look like 'module:function'")

    factors_raw = data.get("factors", {})
    if not isinstance(factors_raw, Mapping):
        raise SpecError("[factors] must be a table")
    factors: dict[str, tuple[Any, ...]] = {}
    for name, levels in factors_raw.items():
        if not isinstance(levels, list) or not levels:
            raise SpecError(f"factor {name!r} needs a non-empty list")
        factors[str(name)] = tuple(levels)

    parameters = data.get("parameters", {})
    if not isinstance(parameters, Mapping):
        raise SpecError("[parameters] must be a table")
    clash = set(parameters) & set(factors)
    if clash:
        raise SpecError(
            f"names used both as parameter and factor: {sorted(clash)}"
        )

    methods = tuple(
        str(m) for m in _list(_table(data, "methods"), "names", "methods")
    )
    if len(set(methods)) != len(methods):
        raise SpecError("method names must be unique")

    seeds = _table(data, "seeds")
    evaluation = _seed_list(seeds.get("evaluation"), "seeds.evaluation")
    calibration = _seed_list(
        seeds.get("calibration", []), "seeds.calibration", allow_empty=True
    )
    if not evaluation:
        raise SpecError("seeds.evaluation needs at least one seed")
    overlap = set(evaluation) & set(calibration)
    if overlap:
        raise SpecError(
            "calibration and evaluation seeds must differ; shared: "
            f"{sorted(overlap)}"
        )

    metrics = tuple(_metric(m) for m in _list(data, "metrics", "top level"))
    names = [m.name for m in metrics]
    if len(set(names)) != len(names):
        raise SpecError("metric names must be unique")

    comparisons = tuple(
        _comparison(c, methods, names) for c in data.get("comparisons", [])
    )

    analysis = data.get("analysis", {})
    if not isinstance(analysis, Mapping):
        raise SpecError("[analysis] must be a table")
    rules = tuple(str(r) for r in analysis.get("rules", []))
    resamples = int(analysis.get("bootstrap_resamples", 10_000))
    confidence = float(analysis.get("confidence", 0.95))
    if resamples < 100:
        raise SpecError("analysis.bootstrap_resamples must be >= 100")
    if not 0.5 < confidence < 1.0:
        raise SpecError("analysis.confidence must be between 0.5 and 1")

    execution = data.get("execution", {})
    if not isinstance(execution, Mapping):
        raise SpecError("[execution] must be a table")
    pause_s = float(execution.get("pause_s", 0.0))
    if pause_s < 0:
        raise SpecError("execution.pause_s must be >= 0")

    spec = ExperimentSpec(
        id=exp_id,
        title=str(exp.get("title", exp_id)),
        question=str(exp.get("question", "")),
        trial=trial,
        parameters=dict(parameters),
        factors=factors,
        methods=methods,
        evaluation_seeds=evaluation,
        calibration_seeds=calibration,
        metrics=metrics,
        comparisons=comparisons,
        rules=rules,
        bootstrap_resamples=resamples,
        confidence=confidence,
        pause_s=pause_s,
        source=source,
        raw=copy.deepcopy(dict(data)),
    )
    _check_links(spec)
    return spec


def _check_links(spec: ExperimentSpec) -> None:
    """Validate the link and fault configuration of every configuration.

    Link errors (package P1, ADR 0006) show when the file is read, not
    in the middle of a run.
    """
    for config in spec.configurations():
        params = spec.trial_parameters(config)
        if not any(
            k in ("link", "faults") or k.startswith("link.") for k in params
        ):
            continue
        try:
            parse_link_config(params)
        except LinkConfigError as exc:
            where = f" (configuration {config})" if config else ""
            raise SpecError(f"link{where}: {exc}") from exc


def _table(data: Mapping[str, Any], key: str) -> Mapping[str, Any]:
    value = data.get(key)
    if not isinstance(value, Mapping):
        raise SpecError(f"missing table [{key}]")
    return value


def _text(table: Mapping[str, Any], key: str, where: str) -> str:
    value = table.get(key)
    if not isinstance(value, str) or not value.strip():
        raise SpecError(f"{where}.{key} must be a non-empty string")
    return value.strip()


def _list(table: Mapping[str, Any], key: str, where: str) -> list[Any]:
    value = table.get(key)
    if not isinstance(value, list) or not value:
        raise SpecError(f"{where}: {key} must be a non-empty list")
    return value


def _seed_list(
    value: Any, where: str, allow_empty: bool = False
) -> tuple[int, ...]:
    if value is None:
        value = []
    if not isinstance(value, list):
        raise SpecError(f"{where} must be a list of integers")
    if not value and not allow_empty:
        raise SpecError(f"{where} must not be empty")
    seeds: list[int] = []
    for s in value:
        if isinstance(s, bool) or not isinstance(s, int) or s < 0:
            raise SpecError(f"{where}: seeds must be integers >= 0")
        seeds.append(s)
    if len(set(seeds)) != len(seeds):
        raise SpecError(f"{where}: seeds must be unique")
    return tuple(seeds)


def _metric(item: Any) -> Metric:
    if not isinstance(item, Mapping):
        raise SpecError("each [[metrics]] entry must be a table")
    name = _text(item, "name", "metrics")
    better = str(item.get("better", "lower"))
    if better not in BETTER_VALUES:
        raise SpecError(
            f"metric {name}: better must be one of {BETTER_VALUES}"
        )
    limit_kind = str(item.get("limit_kind", "max"))
    if limit_kind not in LIMIT_KINDS:
        raise SpecError(
            f"metric {name}: limit_kind must be one of {LIMIT_KINDS}"
        )
    limit = item.get("limit")
    if limit is not None and (
        isinstance(limit, bool) or not isinstance(limit, (int, float))
    ):
        raise SpecError(f"metric {name}: limit must be a number")
    floor = item.get("floor", 0.0)
    if (
        isinstance(floor, bool)
        or not isinstance(floor, (int, float))
        or floor < 0
    ):
        raise SpecError(f"metric {name}: floor must be a number >= 0")
    return Metric(
        name=name,
        unit=str(item.get("unit", "")),
        better=better,
        limit=None if limit is None else float(limit),
        limit_kind=limit_kind,
        description=str(item.get("description", "")),
        floor=float(floor),
    )


def _comparison(
    item: Any, methods: tuple[str, ...], metrics: list[str]
) -> Comparison:
    if not isinstance(item, Mapping):
        raise SpecError("each [[comparisons]] entry must be a table")
    a = _text(item, "method_a", "comparisons")
    b = _text(item, "method_b", "comparisons")
    metric = _text(item, "metric", "comparisons")
    statistic = str(item.get("statistic", "median"))
    for m in (a, b):
        if m not in methods:
            raise SpecError(f"comparison uses unknown method {m!r}")
    if a == b:
        raise SpecError("a comparison needs two different methods")
    if metric not in metrics:
        raise SpecError(f"comparison uses unknown metric {metric!r}")
    if statistic not in STATISTICS:
        raise SpecError(f"comparison statistic must be one of {STATISTICS}")
    return Comparison(a, b, metric, statistic)
