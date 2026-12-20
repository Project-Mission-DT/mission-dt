"""Reports, limit checks and baseline checks of a run directory.

``build_report`` summarises the included evaluation trials per
configuration, method and metric, runs the declared paired comparisons
and checks the declared limits. Calibration trials are counted but never
enter the summaries. ``check_baseline`` compares a run with an earlier
run of the same experiment (regression check of X0).
"""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .records import (
    ROLE_CALIBRATION,
    ROLE_EVALUATION,
    STATUS_EXCLUDED,
    STATUS_FAILED,
    STATUS_OK,
    TrialRecord,
    config_key,
    read_records,
)
from .runner import MANIFEST, TRIALS
from .spec import ExperimentSpec, Metric, parse_spec
from .stats import compare, summarize


def load_run(run_dir: Path) -> tuple[dict[str, Any], list[TrialRecord]]:
    """Return the manifest and the records of a run directory."""
    manifest_path = run_dir / MANIFEST
    if not manifest_path.exists():
        raise FileNotFoundError(f"{manifest_path} not found")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return manifest, read_records(run_dir / TRIALS)


def spec_of(manifest: Mapping[str, Any]) -> ExperimentSpec:
    """Return the specification stored in a manifest."""
    return parse_spec(
        manifest["specification"],
        source=str(manifest.get("specification_file", "")),
    )


def limit_failures(
    spec: ExperimentSpec, records: Sequence[TrialRecord]
) -> list[str]:
    """List the included evaluation trials that break a declared limit."""
    failures = []
    for r in records:
        if r.role != ROLE_EVALUATION or r.status != STATUS_OK:
            continue
        for m in spec.metrics:
            if m.limit is None:
                continue
            value = r.metrics[m.name]
            bad = (m.limit_kind == "max" and value > m.limit) or (
                m.limit_kind == "min" and value < m.limit
            )
            if bad:
                sign = "<=" if m.limit_kind == "max" else ">="
                failures.append(
                    f"trial {r.number} (seed {r.seed}, {r.method}, "
                    f"{config_key(r.config)}): {m.name} = {value:g}, "
                    f"required {sign} {m.limit:g}"
                )
    return failures


def build_report(run_dir: Path) -> dict[str, Any]:
    """Summarise a run: counts, summaries, comparisons and limits."""
    manifest, records = load_run(run_dir)
    spec = spec_of(manifest)
    evaluation = [r for r in records if r.role == ROLE_EVALUATION]
    counts = {
        "planned_evaluation": len(spec.configurations())
        * len(spec.methods)
        * len(spec.evaluation_seeds),
        "recorded": len(records),
        "calibration": sum(r.role == ROLE_CALIBRATION for r in records),
        "ok": sum(r.status == STATUS_OK for r in evaluation),
        "excluded": sum(r.status == STATUS_EXCLUDED for r in evaluation),
        "failed": sum(r.status == STATUS_FAILED for r in evaluation),
    }
    summaries = []
    for config in spec.configurations():
        key = config_key(config)
        for method in spec.methods:
            included = [
                r
                for r in evaluation
                if r.status == STATUS_OK
                and r.method == method
                and config_key(r.config) == key
            ]
            if not included:
                continue
            for metric in spec.metrics:
                values = [r.metrics[metric.name] for r in included]
                summaries.append(
                    {
                        "config": dict(config),
                        "method": method,
                        "metric": metric.name,
                        "unit": metric.unit,
                        **asdict(summarize(values)),
                    }
                )
    comparisons = []
    for c in spec.comparisons:
        for result in compare(
            evaluation,
            c.metric,
            c.method_a,
            c.method_b,
            c.statistic,
            spec.bootstrap_resamples,
            spec.confidence,
        ):
            comparisons.append(asdict(result))
    return {
        "experiment": spec.id,
        "title": spec.title,
        "question": spec.question,
        "run_id": manifest.get("run_id"),
        "quick": manifest.get("quick", False),
        "machine": manifest.get("machine", {}),
        "packages": manifest.get("packages", {}),
        "code": manifest.get("code", {}),
        "rules": list(spec.rules),
        "confidence": spec.confidence,
        "counts": counts,
        "exclusions": [
            {"trial": r.number, "seed": r.seed, "reason": r.exclusion}
            for r in evaluation
            if r.status == STATUS_EXCLUDED
        ],
        "failures": [
            {"trial": r.number, "seed": r.seed, "error": r.error}
            for r in evaluation
            if r.status == STATUS_FAILED
        ],
        "summaries": summaries,
        "comparisons": comparisons,
        "limit_failures": limit_failures(spec, records),
    }


def _fmt(value: Any) -> str:
    if value is None:
        return "-"
    if isinstance(value, float):
        return f"{value:.4g}"
    return str(value)


# Packages named in the report itself; manifest.json lists all of them.
KEY_PACKAGES = ("paho-mqtt",)


def _packages_line(packages: Mapping[str, str]) -> str:
    if not packages:
        return "not recorded"
    named = [
        f"{name} {packages[name]}" for name in KEY_PACKAGES if name in packages
    ]
    return ", ".join(
        [*named, f"{len(packages)} installed (list in manifest.json)"]
    )


def render_markdown(report: Mapping[str, Any]) -> str:
    """Render a report of :func:`build_report` as Markdown."""
    m = report["machine"]
    code = report["code"]
    lines = [
        f"# {report['experiment']}: {report['title']}",
        "",
        f"Question: {report['question']}",
        "",
        f"- Run: {report['run_id']}"
        + (" (quick run, not for results)" if report["quick"] else ""),
        f"- Code: {code.get('commit')} on {code.get('branch')}"
        + (" with uncommitted changes" if code.get("dirty") else ""),
        f"- Machine: {m.get('cpu_model')}, {m.get('logical_cpus')} logical "
        f"CPUs ({m.get('usable_cpus')} usable), {m.get('platform')}"
        + (", WSL" if m.get("wsl") else ""),
        f"- Python: {m.get('python')}",
        f"- Packages: {_packages_line(report.get('packages', {}))}",
        "",
        "## Rules declared before running",
        "",
    ]
    lines += [f"- {r}" for r in report["rules"]] or ["- (none)"]
    c = report["counts"]
    lines += [
        "",
        "## Trials",
        "",
        f"Evaluation trials planned {c['planned_evaluation']}: included "
        f"{c['ok']}, excluded {c['excluded']}, failed {c['failed']}. "
        f"Calibration trials: {c['calibration']} (not summarised).",
        "",
    ]
    for e in report["exclusions"]:
        lines.append(f"- Excluded trial {e['trial']}: {e['reason']}")
    for f in report["failures"]:
        first = (f["error"] or "").splitlines()[-1:] or [""]
        lines.append(f"- Failed trial {f['trial']}: {first[0]}")
    lines += [
        "",
        "## Summaries (included evaluation trials; one value per trial)",
        "",
        "| Configuration | Method | Metric | n | Median | Mean | SD "
        "| Min | Max |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for s in report["summaries"]:
        cfg = ", ".join(f"{k}={v}" for k, v in s["config"].items())
        unit = f" ({s['unit']})" if s["unit"] else ""
        lines.append(
            f"| {cfg or '-'} | {s['method']} | {s['metric']}{unit} | "
            f"{s['n']} | {_fmt(s['median'])} | {_fmt(s['mean'])} | "
            f"{_fmt(s['sd'])} | {_fmt(s['minimum'])} | "
            f"{_fmt(s['maximum'])} |"
        )
    if report["comparisons"]:
        pct = round(100 * report["confidence"])
        lines += [
            "",
            "## Paired comparisons (difference a - b per seed)",
            "",
            f"| Configuration | a | b | Metric | Statistic | Pairs "
            f"| Estimate | {pct}% CI |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for r in report["comparisons"]:
            lines.append(
                f"| {r['config']} | {r['method_a']} | {r['method_b']} | "
                f"{r['metric']} | {r['statistic']} | {r['n_pairs']} | "
                f"{_fmt(r['estimate'])} | [{_fmt(r['ci_low'])}, "
                f"{_fmt(r['ci_high'])}] |"
            )
    lines += ["", "## Limits", ""]
    if report["limit_failures"]:
        lines += [f"- FAIL: {f}" for f in report["limit_failures"]]
    else:
        lines.append("- All declared limits hold.")
    return "\n".join(lines) + "\n"


def write_report(run_dir: Path) -> dict[str, Any]:
    """Write ``report.json`` and ``report.md`` into the run directory."""
    report = build_report(run_dir)
    (run_dir / "report.json").write_text(
        json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8"
    )
    (run_dir / "report.md").write_text(
        render_markdown(report), encoding="utf-8"
    )
    return report


def check_baseline(
    run_dir: Path, baseline_dir: Path, tolerance: float = 0.2
) -> list[str]:
    """Compare medians of a run with a baseline run of the same experiment.

    For each configuration, method and metric with a direction (lower or
    higher is better), the run fails when its median is worse than the
    baseline median by more than ``tolerance`` (relative).
    """
    if tolerance < 0:
        raise ValueError("tolerance must be >= 0")
    current = build_report(run_dir)
    base = build_report(baseline_dir)
    if current["experiment"] != base["experiment"]:
        raise ValueError("the runs belong to different experiments")
    spec = spec_of(load_run(run_dir)[0])
    base_medians = {
        (config_key(s["config"]), s["method"], s["metric"]): s["median"]
        for s in base["summaries"]
    }
    failures = []
    for s in current["summaries"]:
        metric: Metric = spec.metric(s["metric"])
        key = (config_key(s["config"]), s["method"], s["metric"])
        if metric.better == "none" or key not in base_medians:
            continue
        b, v = base_medians[key], s["median"]
        if metric.better == "lower":
            worse = v > b + tolerance * abs(b)
        else:
            worse = v < b - tolerance * abs(b)
        if worse:
            failures.append(
                f"{key[0]} {key[1]} {key[2]}: median {v:g} against "
                f"baseline {b:g} (tolerance {tolerance:.0%})"
            )
    return failures


def package_differences(run_dir: Path, baseline_dir: Path) -> list[str]:
    """List the installed packages whose versions differ from a baseline.

    Both runs must record their packages; when one does not, the list has
    a single line that says so. A difference is not a failure: it tells
    the reader that a regression may come from a package and not from
    the code.
    """
    current = load_run(run_dir)[0].get("packages") or {}
    base = load_run(baseline_dir)[0].get("packages") or {}
    if not current or not base:
        return ["package versions not recorded in both runs"]
    notes = []
    for name in sorted(set(current) | set(base)):
        a, b = current.get(name), base.get(name)
        if a == b:
            continue
        if b is None:
            notes.append(f"{name} {a} installed, absent from the baseline")
        elif a is None:
            notes.append(f"{name} absent, {b} in the baseline")
        else:
            notes.append(f"{name} {a}, baseline {b}")
    return notes
