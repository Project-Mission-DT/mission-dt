"""State of the mission by priority level, and comparison of versions.

A level is read before the ones below it: nothing in a lower level makes
up for a higher one. Weights compare the objectives of one level only and
never change a verdict (decision D11, theorems T2 and T4).
"""

from __future__ import annotations

import enum
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from ..mission.spec import MissionSpec
from .state import FAILS, HOLDS, UNKNOWN


@dataclass(frozen=True)
class LevelStatus:
    """Verdict of a level and the range of its score, from 0 to 1.

    The score is the weight of the objectives that hold. The unknown ones
    make it a range, which only shrinks as reports arrive.
    """

    level: int
    verdict: int
    lowest: float
    highest: float


def status(
    mission: MissionSpec, verdicts: Mapping[str, int]
) -> tuple[LevelStatus, ...]:
    """State of each level, the most important first."""
    found = []
    for level in mission.levels:
        objectives = mission.in_level(level.number)
        lost = math.fsum(
            o.weight for o in objectives if verdicts[o.id] == FAILS
        )
        held = math.fsum(
            o.weight for o in objectives if verdicts[o.id] == HOLDS
        )
        found.append(
            LevelStatus(
                level.number,
                min(verdicts[o.id] for o in objectives),
                min(1.0, held),
                max(0.0, 1.0 - lost),
            )
        )
    return tuple(found)


class Answer(enum.Enum):
    """What can be said about two versions of a mission."""

    EQUIVALENT = "equivalent"
    FIRST = "the first is better"
    SECOND = "the second is better"
    MISSING_DATA = "missing data"
    WEIGHTS = "depends on the weights"


def _never_behind(gains: Sequence[int], tied: Sequence[bool]) -> bool:
    """Tell whether every weight vector of the ranking gives zero or more.

    ``tied[i]`` says that objective ``i`` weighs as much as the next one,
    so the sum is tested only at the end of each tied group.
    """
    total = 0
    for gain, same_as_next in zip(gains, tied, strict=True):
        total += gain
        if not same_as_next and total < 0:
            return False
    return True


def _always_ahead(gains: Sequence[int], tied: Sequence[bool]) -> bool:
    total = 0
    for gain, same_as_next in zip(gains, tied, strict=True):
        total += gain
        if not same_as_next and total <= 0:
            return False
    return True


def _low(verdict: int) -> int:
    return int(verdict == HOLDS)


def _high(verdict: int) -> int:
    return int(verdict != FAILS)


def compare_level(
    first: Sequence[int], second: Sequence[int], tied: Sequence[bool]
) -> tuple[Answer, bool]:
    """Compare the verdicts of one level, in the operator's ranking.

    The answer holds for every value of the unknown verdicts and every
    weight vector that respects the ranking. The flag tells whether the
    better version is ahead in all of those cases, not only never behind.
    """
    if tied and tied[-1]:
        raise ValueError("the last objective has no next one to tie with")
    worst = [_low(a) - _high(b) for a, b in zip(first, second, strict=True)]
    best = [_high(a) - _low(b) for a, b in zip(first, second, strict=True)]
    against = [-gain for gain in best]
    if_lucky = [-gain for gain in worst]
    ahead, behind = _never_behind(worst, tied), _never_behind(against, tied)
    if ahead and behind:
        return Answer.EQUIVALENT, False
    if ahead:
        return Answer.FIRST, _always_ahead(worst, tied)
    if behind:
        return Answer.SECOND, _always_ahead(against, tied)
    if _never_behind(best, tied) or _never_behind(if_lucky, tied):
        return Answer.MISSING_DATA, False
    return Answer.WEIGHTS, False


def compare(
    mission: MissionSpec,
    first: Mapping[str, int],
    second: Mapping[str, int],
) -> Answer:
    """Compare two versions with the same objectives, level by level.

    A lower level is read only while the higher ones do not settle the
    answer. When they do not agree, the answer of the level that blocks
    the conclusion is given.
    """
    so_far = Answer.EQUIVALENT
    for level in mission.levels:
        objectives = mission.in_level(level.number)
        answer, settled = compare_level(
            [first[o.id] for o in objectives],
            [second[o.id] for o in objectives],
            [o.tied_with_next for o in objectives],
        )
        if answer in (Answer.MISSING_DATA, Answer.WEIGHTS):
            return answer
        if so_far == Answer.EQUIVALENT:
            so_far = answer
        elif answer not in (Answer.EQUIVALENT, so_far):
            # Never behind above, but behind here: unknown verdicts above
            # or the weights decide, and neither is known.
            unknown = any(
                UNKNOWN in (first[o.id], second[o.id])
                for above in mission.levels[: level.number - 1]
                for o in mission.in_level(above.number)
            )
            return Answer.MISSING_DATA if unknown else Answer.WEIGHTS
        if settled:
            return so_far
    return so_far
