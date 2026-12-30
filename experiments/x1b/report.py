"""Report of a campaign of X1b: what was flown and what really happened.

Like the one of X1, it holds counts and true verdicts only. The verdicts of
the twin come later, from the records.
"""

from __future__ import annotations

import statistics
from collections import Counter
from collections.abc import Mapping, Sequence
from typing import Any

from experiments.x1.report import (
    _count,
    _limits_table,
    _middle,
    _table,
    _timing_table,
    group_violations,
)

from .plan import BLOCKS, LIMIT, FlightPlan
from .scenario import GROUPS, KINDS

Item = Mapping[str, Any]
BEHIND_M = 5.0
"""A quadcopter farther than this from its track was left behind."""


def _cells(flights: Sequence[FlightPlan], flown: set[str]) -> str:
    planned: Counter[tuple[str, ...]] = Counter()
    done: Counter[tuple[str, ...]] = Counter()
    for f in flights:
        zones = "some" if f.zones else "none"
        key = (f.block, f.form, f.period, zones)
        planned[key] += 1
        done[key] += f.id in flown
    order = sorted(planned, key=lambda k: (BLOCKS.index(k[0]), *k[1:]))
    head = ("Block", "Place", "Time", "Forbidden areas", "Flights", "Flown")
    return _table(head, [(*k, planned[k], done[k]) for k in order])


def _kinds(results: Sequence[Item]) -> tuple[str, str]:
    """Tell what came of each planned violation, and of the other groups."""
    planned = dict.fromkeys(KINDS, 0)
    happened = dict.fromkeys(KINDS, 0)
    others = dict.fromkeys(KINDS, 0)
    seconds: dict[str, list[float]] = {k: [] for k in KINDS}
    calm = calm_broken = 0
    for content in results:
        kinds = content["flight"]["kinds"]
        if kinds is None or content["flight"]["block"] == LIMIT:
            continue
        for group, kind in zip(GROUPS, kinds, strict=True):
            found = group_violations(content, group)
            if kind is None:
                calm += 1
                calm_broken += bool(found)
                continue
            planned[kind] += 1
            own = found.pop(KINDS[kind], [])
            happened[kind] += bool(own)
            others[kind] += bool(found)
            seconds[kind] += [v["end_s"] - v["start_s"] for v in own]
    head = (
        *("Violation", "Objective", "Planned", "Happened"),
        *("With another one", "Median duration (s)"),
    )
    rows = [
        (
            *(k, KINDS[k], planned[k], happened[k], others[k]),
            _middle(seconds[k]),
        )
        for k in KINDS
    ]
    text = (
        f"Groups without a planned violation: {calm}; {calm_broken} of them "
        "broke an objective."
    )
    return _table(head, rows), text


def _quads(content: Item) -> dict[str, float]:
    """Largest distance of each quadcopter from its track."""
    return {
        name: v["track_error_m"]["max"]
        for name, v in content["result"]["vehicles"].items()
        if "quad" in name and v["track_error_m"]
    }


def _check(results: Sequence[Item]) -> str:
    """Compare the answer of the route check with what each one did."""
    rows = []
    for limit in (False, True):
        by_answer: dict[str, list[float]] = {}
        for content in results:
            if (content["flight"]["block"] == LIMIT) != limit:
                continue
            answers = content["about"]["check"]["vehicles"]
            for name, error in _quads(content).items():
                by_answer.setdefault(answers[name]["answer"], []).append(error)
        for answer, errors in sorted(by_answer.items()):
            rows.append(
                (
                    "near the limit" if limit else "all the others",
                    *(answer, len(errors)),
                    sum(e > BEHIND_M for e in errors),
                    *(_middle(errors), f"{max(errors):.1f}"),
                )
            )
    head = (
        *("Flights", "Answer", "Quadcopters"),
        f"Left behind (over {BEHIND_M:g} m)",
        *("Median of the largest distance (m)", "Largest (m)"),
    )
    return _table(head, rows)


def _weather(results: Sequence[Item]) -> str:
    rows = []
    for period in dict.fromkeys(c["flight"]["period"] for c in results):
        here = [
            c["about"]["weather"]
            for c in results
            if c["flight"]["period"] == period
            and c["flight"]["block"] != LIMIT
        ]
        if not here:
            continue
        means = [w["mean_mps"] for w in here]
        gusts = [w["gust_mps"] for w in here]
        rows.append(
            (
                *(period, len(here), f"{statistics.mean(means):.2f}"),
                *(f"{max(means):.1f}", f"{statistics.mean(gusts):.2f}"),
                f"{max(gusts):.1f}",
            )
        )
    head = (
        *("Time", "Flights", "Mean wind over land (m/s)", "Largest"),
        *("Strongest gust, mean (m/s)", "Largest"),
    )
    return _table(head, rows)


def _refused(results: Sequence[Item]) -> str:
    counts: dict[str, Counter[str]] = {
        "places": Counter(),
        "bridge": Counter(),
    }
    seen = set()
    for content in results:
        name = content["flight"]["pair"]
        if name in seen:  # both flights of a pair share their draws
            continue
        seen.add(name)
        where = "bridge" if content["flight"]["form"] == "x1" else "places"
        counts[where].update(content["about"].get("refused_before", {}))
    rows = [
        (where, why, number)
        for where, found in counts.items()
        for why, number in found.most_common()
    ]
    return _table(("Flights", "Reason", "Draws refused"), rows)


def report_text(
    about: Item,
    flights: Sequence[FlightPlan],
    journal: Sequence[Item],
    results: Sequence[Item],
) -> str:
    """Write the report of a campaign, finished or not."""
    flown = {content["flight"]["id"] for content in results}
    past = [line["flight"] for line in journal if line.get("over_limits")]
    unsettled = sum(
        verdict["met"] is None
        for content in results
        for verdict in content["result"]["verdicts"].values()
    )
    alerts = sum(len(content["result"]["alerts"]) for content in results)
    lines = [
        f"# Campaign of X1b: {about['purpose']}",
        "",
        f"- Master seed: `{about['master_seed']}`, registered at "
        f"{about['created_utc']}",
        f"- Code: commit `{about['code'].get('commit')}`, digest "
        f"`{about['code_digest']}`",
        f"- Flights: {len(flown)} of {len(flights)}",
        f"- Attempts: {len(journal)}. Flown again because the computer fell "
        f"behind: {_count(journal, 'again')}. Failed: "
        f"{_count(journal, 'failed')}. Given up: "
        f"{_count(journal, 'given up')}",
        f"- Flights past a declared limit: {', '.join(past) or 'none'}",
        f"- Objectives without a true verdict: {unsettled}",
        f"- Alerts kept: {alerts}",
        "",
        "## How well the computer kept up",
        "",
        _timing_table(journal),
        "",
    ]
    if results:
        kinds, calm = _kinds(results)
        parts = {
            "Planned violations": f"{kinds}\n\n{calm}",
            "Weather": _weather(results),
            "Route check and what happened": _check(results),
            "Draws refused before the flights": _refused(results),
            "Limits of motion and errors": _limits_table(results),
        }
        for title, text in parts.items():
            lines += [f"## {title}", "", text, ""]
    lines += ["## Types of flight", "", _cells(flights, flown), ""]
    return "\n".join(lines)
