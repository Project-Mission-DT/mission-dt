"""Reports, limit checks and baseline checks of a run directory.

``build_report`` summarises the included evaluation trials per
configuration, method and metric, runs the declared paired comparisons
and checks the declared limits. Calibration trials are counted but never
enter the summaries. ``check_baseline`` compares a run with baseline
runs of the same experiment (regression check of X0): with several
baseline sessions, against the prediction interval for one new session
(ADR 0004); with a single baseline run, against a relative tolerance.
``session_summary`` describes how a metric varies over sessions.
"""

from __future__ import annotations

import json
import os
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
from .stats import SessionSpread, compare, session_spread, summarize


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


def find_runs(
    paths: Sequence[Path],
    experiment: str | None = None,
    exclude: Path | None = None,
) -> list[Path]:
    """Return the run directories named by ``paths``.

    A path that holds ``manifest.json`` is a run directory; any other
    folder is searched for run directories at any depth (a batch of
    sessions, say), leaving out ``exclude``. With ``experiment``, only
    runs of that experiment are kept. The result is sorted and has no
    duplicates.
    """
    found: set[Path] = set()
    skip = Path(exclude).resolve() if exclude is not None else None
    for path in paths:
        path = Path(path)
        if (path / MANIFEST).exists():
            candidates = [path]
        elif path.is_dir():
            candidates = [
                m.parent
                for m in path.rglob(MANIFEST)
                if m.parent.resolve() != skip
            ]
        else:
            raise FileNotFoundError(f"{path} is not a run or a folder")
        for run_dir in candidates:
            if experiment is not None:
                manifest = json.loads(
                    (run_dir / MANIFEST).read_text(encoding="utf-8")
                )
                if manifest.get("experiment") != experiment:
                    continue
            found.add(run_dir.resolve())
    return sorted(found)


def _session_medians(
    run_dirs: Sequence[Path],
) -> dict[tuple[str, str, str], list[float]]:
    """Median of each configuration, method and metric, per run."""
    values: dict[tuple[str, str, str], list[float]] = {}
    for run_dir in run_dirs:
        for s in build_report(run_dir)["summaries"]:
            key = (config_key(s["config"]), s["method"], s["metric"])
            values.setdefault(key, []).append(s["median"])
    return values


#: Default level of the prediction interval of the regression check. A
#: session tests about a hundred metrics, so 95 % would flag several of them
#: by chance in most sessions (ADR 0004).
DEFAULT_LEVEL = 0.99


def baseline_deviations(
    run_dir: Path,
    baseline: Path | Sequence[Path],
    tolerance: float = 0.2,
    level: float = DEFAULT_LEVEL,
) -> list[tuple[tuple[str, str, str], str]]:
    """Return the metrics of a run that are worse than its baseline.

    Each entry is ``(key, message)`` with ``key`` = (configuration, method,
    metric). ``baseline`` names run directories or folders that hold them
    (see ``find_runs``); a folder search leaves the run itself out. Only
    metrics with a direction (lower or higher is better) are checked, and
    a worsening smaller than the metric's ``floor`` never counts.

    With two or more baseline sessions, a metric deviates when its median
    is worse than the mean of the session medians by more than the
    half-width of the prediction interval for one new session at
    ``level``. With a single baseline run, the allowed worsening is
    ``tolerance`` times the baseline median.
    """
    if tolerance < 0:
        raise ValueError("tolerance must be >= 0")
    current = build_report(run_dir)
    paths = [baseline] if isinstance(baseline, (str, Path)) else baseline
    runs = find_runs(
        [Path(p) for p in paths],
        experiment=current["experiment"],
        exclude=run_dir,
    )
    if not runs:
        raise ValueError(f"no baseline run of {current['experiment']} found")
    spec = spec_of(load_run(run_dir)[0])
    base = _session_medians(runs)
    deviations = []
    for s in current["summaries"]:
        metric: Metric = spec.metric(s["metric"])
        key = (config_key(s["config"]), s["method"], s["metric"])
        if metric.better == "none" or len(base.get(key, [])) != len(runs):
            continue
        spread = session_spread(base[key], level)
        if spread.half_width is None:
            allowed = max(tolerance * abs(spread.mean), metric.floor)
            rule = f"tolerance {tolerance:.0%}, floor {metric.floor:g}"
        else:
            allowed = max(spread.half_width, metric.floor)
            rule = (
                f"{level:.0%} prediction bound of {spread.k} sessions, "
                f"sd {spread.sd:.3g}, floor {metric.floor:g}"
            )
        v = s["median"]
        if metric.better == "lower":
            worse = v > spread.mean + allowed
        else:
            worse = v < spread.mean - allowed
        if worse:
            deviations.append(
                (
                    key,
                    f"{key[0]} {key[1]} {key[2]}: median {v:g} against "
                    f"baseline {spread.mean:g} ({rule})",
                )
            )
    return deviations


def check_baseline(
    run_dir: Path,
    baseline: Path | Sequence[Path],
    tolerance: float = 0.2,
    level: float = DEFAULT_LEVEL,
) -> list[str]:
    """Return the messages of ``baseline_deviations`` for one run."""
    return [
        message
        for _, message in baseline_deviations(
            run_dir, baseline, tolerance, level
        )
    ]


def confirm_deviations(
    run_dir: Path,
    confirm_dir: Path,
    baseline: Path | Sequence[Path],
    tolerance: float = 0.2,
    level: float = DEFAULT_LEVEL,
) -> tuple[list[str], list[str]]:
    """Split the deviations of a run into confirmed and unconfirmed.

    ``confirm_dir`` is a second session of the same experiment and the same
    code commit. A deviation is confirmed when the second session deviates
    on the same configuration, method and metric (ADR 0004); a regression
    is a confirmed deviation. Returns ``(confirmed, unconfirmed)`` messages
    of the first run.
    """
    first = load_run(run_dir)[0]
    second = load_run(confirm_dir)[0]
    if first.get("experiment") != second.get("experiment"):
        raise ValueError("the confirmation run is of another experiment")
    commit = (first.get("code") or {}).get("commit")
    if commit is None or commit != (second.get("code") or {}).get("commit"):
        raise ValueError("the confirmation run is of another code commit")
    if Path(run_dir).resolve() == Path(confirm_dir).resolve():
        raise ValueError("the confirmation run must be another session")
    exclude = [run_dir, confirm_dir]
    paths = [baseline] if isinstance(baseline, (str, Path)) else baseline
    runs = [
        r
        for r in find_runs(
            [Path(p) for p in paths], experiment=first.get("experiment")
        )
        if r not in {Path(e).resolve() for e in exclude}
    ]
    if not runs:
        raise ValueError("no baseline run found")
    a = baseline_deviations(run_dir, runs, tolerance, level)
    b = {
        key
        for key, _ in baseline_deviations(confirm_dir, runs, tolerance, level)
    }
    confirmed = [message for key, message in a if key in b]
    unconfirmed = [message for key, message in a if key not in b]
    return confirmed, unconfirmed


def package_differences(
    run_dir: Path, baseline: Path | Sequence[Path]
) -> list[str]:
    """List the installed packages whose versions differ from a baseline.

    Every baseline run named by ``baseline`` is compared; each difference
    is listed once. When a run records no packages, a single line says
    so. A difference is not a failure: it tells the reader that a
    regression may come from a package and not from the code.
    """
    manifest = load_run(run_dir)[0]
    current = manifest.get("packages") or {}
    paths = [baseline] if isinstance(baseline, (str, Path)) else baseline
    runs = find_runs(
        [Path(p) for p in paths], experiment=manifest.get("experiment")
    )
    notes: list[str] = []
    for base_dir in runs:
        base = load_run(base_dir)[0].get("packages") or {}
        if not current or not base:
            line = "package versions not recorded in both runs"
            if line not in notes:
                notes.append(line)
            continue
        for name in sorted(set(current) | set(base)):
            a, b = current.get(name), base.get(name)
            if a == b:
                continue
            if b is None:
                line = f"{name} {a} installed, absent from the baseline"
            elif a is None:
                line = f"{name} absent, {b} in the baseline"
            else:
                line = f"{name} {a}, baseline {b}"
            if line not in notes:
                notes.append(line)
    return notes


def _portable_path(path: Path, relative_to: Path | None) -> str:
    """Return a path without the machine's folders: relative, with ``/``."""
    path = Path(path).resolve()
    if relative_to is not None:
        try:
            return Path(
                os.path.relpath(path, Path(relative_to).resolve())
            ).as_posix()
        except ValueError:  # another drive on Windows
            pass
    return "/".join(path.parts[-3:])


def session_summary(
    run_dirs: Sequence[Path],
    level: float = DEFAULT_LEVEL,
    relative_to: Path | None = None,
) -> dict[str, Any]:
    """Describe how each metric varies over the sessions of one experiment.

    Each run directory is one session; its value for a configuration,
    method and metric is the median of its included trials. Run
    directories are recorded relative to ``relative_to`` (by default by
    their last three parts), so the summary holds no absolute path.
    """
    if not run_dirs:
        raise ValueError("no sessions")
    sessions = []
    experiment = None
    for run_dir in run_dirs:
        manifest = load_run(run_dir)[0]
        report = build_report(run_dir)
        if experiment is None:
            experiment = report["experiment"]
        elif report["experiment"] != experiment:
            raise ValueError("the sessions belong to different experiments")
        sessions.append(
            {
                "run_dir": _portable_path(run_dir, relative_to),
                "run_id": report["run_id"],
                "created_utc": manifest.get("created_utc"),
                "commit": (manifest.get("code") or {}).get("commit"),
                "dirty": (manifest.get("code") or {}).get("dirty"),
                "quick": manifest.get("quick"),
                "ok": report["counts"]["ok"],
                "failed": report["counts"]["failed"],
                "limit_failures": len(report["limit_failures"]),
            }
        )
    spec = spec_of(load_run(run_dirs[0])[0])
    rows = []
    for (cfg, method, metric_name), values in sorted(
        _session_medians(run_dirs).items()
    ):
        metric = spec.metric(metric_name)
        spread: SessionSpread = session_spread(values, level)
        rows.append(
            {
                "config": cfg,
                "method": method,
                "metric": metric_name,
                "unit": metric.unit,
                "better": metric.better,
                "floor": metric.floor,
                **asdict(spread),
            }
        )
    return {
        "experiment": experiment,
        "title": spec.title,
        "level": level,
        "k": len(sessions),
        "sessions": sessions,
        "rows": rows,
    }


def render_sessions_markdown(summary: Mapping[str, Any]) -> str:
    """Render a session summary as Markdown."""
    lines = [
        f"# {summary['experiment']} over {summary['k']} sessions: "
        f"{summary['title']}",
        "",
        "Each value is one session's median of its included trials. "
        "The half-width is that of the "
        f"{summary['level']:.0%} prediction interval for one new session "
        "(the regression check of ADR 0004 uses the larger of it and the "
        "floor).",
        "",
        "## Sessions",
        "",
        "| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok "
        "| Failed | Limit failures |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for s in summary["sessions"]:
        commit = (s["commit"] or "")[:7]
        lines.append(
            f"| {s['run_id']} | {s['created_utc']} | {commit} | "
            f"{'yes' if s['dirty'] else 'no'} | "
            f"{'yes' if s['quick'] else 'no'} | {s['ok']} | {s['failed']} | "
            f"{s['limit_failures']} |"
        )
    lines += [
        "",
        "## Metrics",
        "",
        "| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max "
        "| Half-width | Floor |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in summary["rows"]:
        unit = f" ({r['unit']})" if r["unit"] else ""
        cv = (
            f"{100 * r['sd'] / abs(r['mean']):.1f}%"
            if r["sd"] is not None and r["mean"]
            else "-"
        )
        cfg = ", ".join(f"{k}={v}" for k, v in json.loads(r["config"]).items())
        lines.append(
            f"| {cfg} | {r['method']} | {r['metric']}{unit} | "
            f"{r['k']} | {_fmt(r['mean'])} | {_fmt(r['sd'])} | {cv} | "
            f"{_fmt(r['minimum'])} | {_fmt(r['maximum'])} | "
            f"{_fmt(r['half_width'])} | {_fmt(r['floor'])} |"
        )
    return "\n".join(lines) + "\n"


def write_session_summaries(
    paths: Sequence[Path], out_dir: Path, level: float = DEFAULT_LEVEL
) -> list[Path]:
    """Write ``sessions-<experiment>.md`` and ``.json`` for each experiment.

    The sessions are the run directories found under ``paths``.
    """
    by_experiment: dict[str, list[Path]] = {}
    for run_dir in find_runs([Path(p) for p in paths]):
        manifest = load_run(run_dir)[0]
        by_experiment.setdefault(str(manifest["experiment"]), []).append(
            run_dir
        )
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for experiment, runs in sorted(by_experiment.items()):
        summary = session_summary(runs, level, relative_to=out_dir)
        md = out_dir / f"sessions-{experiment}.md"
        md.write_text(render_sessions_markdown(summary), encoding="utf-8")
        (out_dir / f"sessions-{experiment}.json").write_text(
            json.dumps(summary, indent=2), encoding="utf-8"
        )
        written.append(md)
    return written
