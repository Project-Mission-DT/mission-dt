"""The mission file of one flight of X1b.

Vehicles, groups and objectives are those of X1 (``x1.toml``), so the two
experiments can be compared. The regions follow the place of the flight,
and each forbidden area adds one safety objective.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from pathlib import Path

from mission_dt.mission.geometry import Point

from .course import CORRIDOR_M, FLIGHT, Course, Zone

ROOT = Path(__file__).resolve().parents[2]
X1 = ROOT / "configs" / "missions" / "x1.toml"
FIRST_REGION = "[regions.g1-sector]"
FIRST_LEVEL = "[[levels]]"
ABOUT = '"Three groups go around an island, over water and land"'


def _points(points: Sequence[Point]) -> str:
    return "[" + ", ".join(f"[{x:.2f}, {y:.2f}]" for x, y in points) + "]"


def _polygon(name: str, points: Sequence[Point]) -> str:
    return f"[regions.{name}]\nvertices_m = {_points(points)}\n"


def _corridor(name: str, points: Sequence[Point]) -> str:
    return (
        f"[regions.{name}]\npath_m = {_points(points)}\n"
        f"width_m = {CORRIDOR_M:g}\n"
    )


def _regions(group: str, course: Course) -> list[str]:
    places = course.places()
    return [
        _polygon(f"{group}-sector", course.sector()),
        _corridor(f"{group}-boat-path", course.lane_points(course.boat)),
        _corridor(f"{group}-quad-path", course.lane_points(course.quad)),
        *(
            _polygon(f"{group}-{name}", course.square(center))
            for name, center in places.items()
        ),
    ]


def _levels(text: str, zones: Sequence[Zone]) -> str:
    """Put the forbidden areas right after the distance between vehicles."""
    if not zones:
        return text
    names = "".join(f'    "{z.group}-zone",\n' for z in zones)
    text = text.replace('    "keep-apart",\n', f'    "keep-apart",\n{names}')
    ties = '"equal", ' * (len(zones) - 1)
    return text.replace(
        '    "slightly",\n', f'    "slightly",\n    {ties}"slightly",\n', 1
    )


def _objective(zone: Zone) -> str:
    domain = "aerial" if zone.forbids == FLIGHT else "surface"
    return (
        f"[objectives.{zone.group}-zone]\n"
        'type = "stay_outside"\nscope = "mission"\n'
        f'domain = "{domain}"\nregion = "{zone.group}-zone"\n'
        f'description = "No {zone.forbids} here"\n'
    )


def mission_text(name: str, courses: Mapping[str, Course]) -> str:
    """Write the mission of a flight."""
    whole = X1.read_text(encoding="utf-8")
    head, _, rest = whole.partition(FIRST_REGION)
    levels, _, objectives = rest.partition("[objectives.keep-apart]")
    levels = FIRST_LEVEL + levels.partition(FIRST_LEVEL)[2]
    head = "schema" + head.partition("\nschema")[2]  # without its comments
    head = re.sub(r'(?m)^id = "x1.*"$', f'id = "{name}"', head, count=1)
    head = re.sub(r"(?m)^description = .*$", f"description = {ABOUT}", head)
    zones = [c.zone for c in courses.values() if c.zone is not None]
    regions = [r for g, c in courses.items() for r in _regions(g, c)]
    regions += [_polygon(f"{z.group}-zone", z.vertices()) for z in zones]
    return "\n".join(
        [
            head.rstrip() + "\n",
            *regions,
            _levels(levels.rstrip() + "\n", zones),
            "[objectives.keep-apart]" + objectives.rstrip() + "\n",
            *(_objective(z) for z in zones),
        ]
    )
