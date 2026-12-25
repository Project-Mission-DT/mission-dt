"""Command line of the mission declaration.

Example, from the repository root::

    python -m mission_dt.mission configs/missions/river-survey.toml

It prints the objectives by priority, with their weights, and what the
declared limits do not allow the twin to confirm. The exit status is 0
when the mission is ready, 1 when some objective can never be confirmed
or contradicts another one, and 2 when the file is invalid.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from .feasibility import CONTRADICTION, NEVER_SURE, Finding, check_mission
from .objectives import needs_absolute_position
from .parse import MissionError, load_mission
from .spec import GROUP, MISSION, MissionSpec

EXPLANATIONS = {
    CONTRADICTION: "no position satisfies it",
    NEVER_SURE: "too little room to confirm it, even with a fresh report",
    "not guaranteed": "may stay unknown at times with normal telemetry",
}


def summary(mission: MissionSpec, findings: Sequence[Finding]) -> str:
    """Return the mission and the findings as plain text."""
    lines = [
        f"Mission {mission.id} ({mission.digest}): "
        f"vehicles {len(mission.vehicles)}, groups {len(mission.groups)}, "
        f"objectives {len(mission.objectives)}, {mission.duration_s:g} s",
    ]
    for level in mission.levels:
        lines.append(f"Level {level.number}, {level.name}")
        for objective in mission.in_level(level.number):
            target = objective.target
            if objective.scope == GROUP:
                target = f"group {target}"
            elif objective.scope != MISSION:
                target = f"vehicle {target}"
            absolute = needs_absolute_position(objective.formula)
            lines.append(
                f"  {objective.weight:6.1%}  {objective.id}: "
                f"{objective.kind}, {target}"
                f"{' [absolute position]' if absolute else ''}"
            )
    if not findings:
        lines.append("Every objective leaves enough room to be confirmed.")
    for finding in findings:
        numbers = ""
        if finding.severity != CONTRADICTION:
            unit = f" {finding.unit}" if finding.unit else ""
            numbers = (
                f"; room {finding.room:.1f}{unit}, "
                f"needs {finding.needed:.1f}{unit}"
            )
        if finding.share is not None:
            numbers = (
                f"; only {finding.share:.0%} of its area leaves the "
                f"{finding.needed:.1f} m needed"
            )
        lines.append(
            f"{finding.severity.upper()}: {finding.objective}, "
            f"{finding.about}: {EXPLANATIONS[finding.severity]}{numbers}"
        )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """Check one mission file and print its summary."""
    parser = argparse.ArgumentParser(
        prog="python -m mission_dt.mission",
        description="Check a mission declaration and show its objectives.",
    )
    parser.add_argument("mission", type=Path, help="mission file (TOML)")
    args = parser.parse_args(argv)
    try:
        mission = load_mission(args.mission)
    except MissionError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    findings = check_mission(mission)
    print(summary(mission, findings))
    blocking = (CONTRADICTION, NEVER_SURE)
    return int(any(f.severity in blocking for f in findings))
