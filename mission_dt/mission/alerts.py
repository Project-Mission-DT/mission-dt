"""What went wrong in a mission, one line for each stretch.

An alert says which objective was broken, by which vehicles, from when to
when, and where each vehicle was at both moments. These alerts come from
the judge, that knows the true state; those of the twin have the same
fields, with another ``source``.
"""

from __future__ import annotations

import bisect
from collections.abc import Mapping, Sequence
from typing import Any

from ..record.format import TrueState
from .judge import Truth
from .spec import MissionSpec

TRUE = "true state"


def _place(
    states: Sequence[TrueState], t: float, mission: MissionSpec
) -> dict[str, float] | None:
    """Return the true position nearest in time to ``t``."""
    if not states:
        return None
    i = bisect.bisect_left(states, t, key=lambda s: s.t)
    state = min(states[max(0, i - 1) : i + 1], key=lambda s: abs(s.t - t))
    east, north = mission.frame.to_local(state.lat, state.lon)
    return {
        "lat": state.lat,
        "lon": state.lon,
        "east_m": round(east, 2),
        "north_m": round(north, 2),
        "altitude_m": round(state.alt, 2),
    }


def alerts_of(
    mission: MissionSpec,
    truths: Mapping[str, Truth],
    states: Mapping[str, Sequence[TrueState]],
    t0: float,
) -> list[dict[str, Any]]:
    """List every violation as an alert, in order of time.

    ``ended`` is false when the objective was still broken at the end of
    the mission.
    """
    found = []
    for name, truth in truths.items():
        objective = mission.objectives[name]
        for v in truth.violations:
            found.append(
                {
                    "objective": name,
                    "type": objective.kind,
                    "level": objective.level,
                    "scope": objective.scope,
                    "target": objective.target,
                    "vehicles": list(v.vehicles),
                    "groups": sorted(
                        g.id
                        for g in mission.groups.values()
                        if set(g.vehicles) & set(v.vehicles)
                    ),
                    "start_s": v.start_s,
                    "end_s": v.end_s,
                    "known_s": v.known_s,
                    "ended": v.end_s < mission.duration_s,
                    "depth": v.depth,
                    "start": {
                        vehicle: _place(
                            states[vehicle], t0 + v.start_s, mission
                        )
                        for vehicle in v.vehicles
                    },
                    "end": {
                        vehicle: _place(states[vehicle], t0 + v.end_s, mission)
                        for vehicle in v.vehicles
                    },
                    "source": TRUE,
                }
            )
    found.sort(key=lambda a: (a["start_s"], a["objective"], a["vehicles"]))
    return [{"id": i, **alert} for i, alert in enumerate(found, 1)]
