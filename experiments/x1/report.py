"""Report of a campaign of X1: what was flown and what really happened.

It holds counts and the true verdicts only. The verdicts of the twin come
later, from the records.
"""

from __future__ import annotations

import statistics
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

from .plan import CALIBRATION, PLANNED, RANDOM, FlightPlan
from .scenario import GROUPS, KINDS

FRAME_S = 0.125
TYPES = tuple(dict.fromkeys(KINDS.values()))
BLOCKS = (CALIBRATION, PLANNED, RANDOM)
MEASURES = (
    ("level_rate_mps", "Horizontal speed", "m/s"),
    ("vertical_rate_mps", "Vertical speed", "m/s"),
    ("acceleration_mps2", "Horizontal acceleration", "m/s²"),
    ("position_error_m", "Position error", "m"),
    ("altitude_error_m", "Altitude error", "m"),
    ("velocity_error_mps", "Velocity error", "m/s"),
)

Item = Mapping[str, Any]


def type_of(objective: str) -> str:
    """Type of an objective of the mission of X1, from its name."""
    name = objective.partition("-")[2] if objective[0] == "g" else objective
    return "path" if name.endswith("path") else name


def group_violations(content: Item, group: str) -> dict[str, list[Item]]:
    """Find the true violations of a group in a flight, by objective."""
    found: dict[str, list[Item]] = {}
    for objective, verdict in content["result"]["verdicts"].items():
        for violation in verdict["when"]:
            if violation["vehicles"][0].partition("-")[0] == group:
                found.setdefault(type_of(objective), []).append(violation)
    return found


def _table(head: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    lines = [head, ["---"] * len(head), *rows]
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in lines)


def _middle(values: Sequence[float]) -> str:
    return f"{statistics.median(values):.1f}" if values else "-"


def _planned_table(results: Sequence[Item]) -> tuple[str, int, int]:
    """Tell what came of each planned violation, and of the other groups."""
    planned = dict.fromkeys(KINDS, 0)
    happened = dict.fromkeys(KINDS, 0)
    others = dict.fromkeys(KINDS, 0)
    seconds: dict[str, list[float]] = {k: [] for k in KINDS}
    depth: dict[str, list[float]] = {k: [] for k in KINDS}
    calm = calm_broken = 0
    for content in results:
        kinds = content["flight"]["kinds"]
        if kinds is None:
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
            depth[kind] += [v["depth"] for v in own if v["depth"] is not None]
    rows = [
        (
            kind,
            KINDS[kind],
            planned[kind],
            happened[kind],
            others[kind],
            _middle(seconds[kind]),
            _middle(depth[kind]),
        )
        for kind in KINDS
    ]
    head = (
        "Violation",
        "Objective",
        "Planned",
        "Happened",
        "With another one",
        "Median duration (s)",
        "Median depth (m)",
    )
    return _table(head, rows), calm, calm_broken


def _random_table(results: Sequence[Item]) -> str:
    groups = 0
    broken = dict.fromkeys(TYPES, 0)
    count = dict.fromkeys(TYPES, 0)
    brief = dict.fromkeys(TYPES, 0)
    seconds: dict[str, list[float]] = {t: [] for t in TYPES}
    for content in results:
        if content["flight"]["kinds"] is not None:
            continue
        for group in GROUPS:
            groups += 1
            for name, items in group_violations(content, group).items():
                spans = [v["end_s"] - v["start_s"] for v in items]
                broken[name] += 1
                count[name] += len(items)
                brief[name] += sum(s < FRAME_S for s in spans)
                seconds[name] += spans
    head = (
        "Objective",
        f"Groups that broke it (of {groups})",
        "Violations",
        "Shorter than a frame",
        "Median duration (s)",
    )
    rows = [
        (t, broken[t], count[t], brief[t], _middle(seconds[t])) for t in TYPES
    ]
    return _table(head, rows)


def _limits_table(results: Sequence[Item]) -> str:
    largest: dict[str, dict[str, float]] = {}
    for content in results:
        for name, vehicle in content["result"]["vehicles"].items():
            kind = "boat" if "boat" in name else "quadcopter"
            seen = largest.setdefault(kind, {})
            for key, value in vehicle["observed"].items():
                seen[key] = max(seen.get(key, 0.0), value)
    head = ("Largest value seen", *(f"{k}s" for k in largest))
    rows = [
        (
            f"{label} ({unit})",
            *(f"{seen[key]:.2f}" for seen in largest.values()),
        )
        for key, label, unit in MEASURES
    ]
    return _table(head, rows)


def _timing_table(journal: Sequence[Item]) -> str:
    """Compare the attempts by the number of missions at a time."""
    rows = []
    for together in sorted({line["together"] for line in journal}):
        lines = [x for x in journal if x["together"] == together]
        gaps = [x["timing"]["gap_max_ms"] for x in lines if "timing" in x]
        rows.append(
            (
                together,
                len({x["round"] for x in lines}),
                len(lines),
                sum(bool(x.get("spoiled")) for x in lines),
                _middle(gaps),
                f"{max(gaps):.1f}" if gaps else "-",
            )
        )
    head = (
        "Missions at a time",
        "Rounds",
        "Attempts",
        "Spoiled",
        "Median largest gap (ms)",
        "Worst gap (ms)",
    )
    return _table(head, rows)


def _count(journal: Sequence[Item], status: str) -> int:
    return sum(line["status"] == status for line in journal)


def report_text(
    about: Item,
    flights: Sequence[FlightPlan],
    journal: Sequence[Item],
    results: Sequence[Item],
) -> str:
    """Write the report of a campaign, finished or not."""
    flown = {content["flight"]["id"] for content in results}
    blocks = [
        (
            block,
            sum(f.block == block for f in flights),
            sum(f.block == block and f.id in flown for f in flights),
        )
        for block in BLOCKS
    ]
    past = [line["flight"] for line in journal if line.get("over_limits")]
    unsettled = sum(
        verdict["met"] is None
        for content in results
        for verdict in content["result"]["verdicts"].values()
    )
    lines = [
        f"# Campaign of X1: {about['purpose']}",
        "",
        f"- Master seed: `{about['master_seed']}`, registered at "
        f"{about['created_utc']}",
        f"- Code: commit `{about['code'].get('commit')}`, digest "
        f"`{about['code_digest']}`",
        f"- Attempts: {len(journal)}. Flown again because the computer fell "
        f"behind: {_count(journal, 'again')}. Failed: "
        f"{_count(journal, 'failed')}. Given up: "
        f"{_count(journal, 'given up')}",
        f"- Flights past a declared limit: {', '.join(past) or 'none'}",
        f"- Objectives without a true verdict: {unsettled}",
        "",
        _table(("Block", "Flights", "Flown"), blocks),
        "",
        "## How well the computer kept up",
        "",
        _timing_table(journal),
        "",
    ]
    if not results:
        return "\n".join(lines)
    planned, calm, calm_broken = _planned_table(results)
    lines += [
        "## Planned violations",
        "",
        "Planned flights and half of the calibration flights. The numbers "
        "are groups; a flight has three. Depth of a battery violation: "
        "distance to the right place.",
        "",
        planned,
        "",
        f"Groups without a planned violation: {calm}; {calm_broken} of them "
        "broke an objective.",
        "",
        "## Random flights",
        "",
        _random_table(results),
        "",
        "## Limits of motion and errors",
        "",
        _limits_table(results),
        "",
    ]
    return "\n".join(lines)
