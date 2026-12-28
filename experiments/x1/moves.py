"""Where a vehicle of X1 is at each time, built from smooth moves.

A vehicle always follows an *aim*: a function that gives a place for each
time, such as its place in the group or a fixed point. A move takes it
from one aim to the next with a smooth start and a smooth end, so that the
autopilot can follow. Places are metres east and north of the center of
the group's sector, and metres of altitude.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

Place = tuple[float, float, float]
Aim = Callable[[float], Place]

PEAK = 1.5
"""Highest speed of a smooth move, divided by its mean speed."""


def _smooth(u: float) -> float:
    """Share of the way made at the share ``u`` of the time."""
    return u * u * (3.0 - 2.0 * u)


def plus(aim: Aim, east: float, north: float, up: float = 0.0) -> Aim:
    """Aim beside another one."""

    def beside(t: float) -> Place:
        x, y, z = aim(t)
        return x + east, y + north, z + up

    return beside


def at_height(aim: Aim, altitude_m: float) -> Aim:
    """Aim over or under another one, at a fixed altitude."""

    def level(t: float) -> Place:
        x, y, _ = aim(t)
        return x, y, altitude_m

    return level


def fixed(place: Place) -> Aim:
    """Aim that does not move."""
    return lambda _t: place


@dataclass(frozen=True)
class Speeds:
    """Highest speeds and acceleration of the moves of one vehicle."""

    level_mps: float
    up_mps: float = 1.8
    down_mps: float = 1.2
    acceleration_mps2: float = 1.5


@dataclass(frozen=True)
class _Move:
    start: float
    end: float
    aim: Aim


class Itinerary:
    """The aims of one vehicle, one after the other."""

    def __init__(self, first: Aim) -> None:
        self.first = first
        self._moves: list[_Move] = []

    @property
    def free_at(self) -> float:
        """Time at which the last move ends."""
        return self._moves[-1].end if self._moves else 0.0

    def place(self, t: float) -> Place:
        """Place of the vehicle at time ``t``."""
        where = self.first(t)
        for move in self._moves:
            if t <= move.start:
                break
            goal = move.aim(t)
            if t >= move.end:
                where = goal
                continue
            s = _smooth((t - move.start) / (move.end - move.start))
            x, y, z = (
                a + s * (b - a) for a, b in zip(where, goal, strict=True)
            )
            where = x, y, z
        return where

    def announced(self, t: float) -> Itinerary:
        """Keep only the moves that had started by ``t``."""
        known = Itinerary(self.first)
        known._moves = [move for move in self._moves if move.start <= t]
        return known

    def seconds(self, aim: Aim, start: float, speeds: Speeds) -> float:
        """Time that a move to ``aim`` needs when it starts at ``start``."""
        a, b = self.place(start), aim(start)
        level = math.hypot(b[0] - a[0], b[1] - a[1])
        climb = b[2] - a[2]
        vertical = speeds.up_mps if climb > 0 else speeds.down_mps
        way = max(level, abs(climb))
        return max(
            PEAK * level / speeds.level_mps,
            PEAK * abs(climb) / vertical,
            math.sqrt(6.0 * way / speeds.acceleration_mps2),
            1.0,
        )

    def go(self, aim: Aim, start: float, speeds: Speeds) -> float:
        """Add a move and return the time at which it ends."""
        if start < self.free_at:
            raise ValueError(
                f"a move starts at {start:.1f} s, before the last one ends "
                f"at {self.free_at:.1f} s"
            )
        end = start + self.seconds(aim, start, speeds)
        self._moves.append(_Move(start, end, aim))
        return end

    def reach(self, aim: Aim, end: float, speeds: Speeds) -> float:
        """Add a move that ends at ``end`` and return its start.

        A vehicle that is still busy leaves as soon as it is free, and
        arrives later rather than going faster than its speeds allow.
        """
        start = end
        for _ in range(8):
            start = end - self.seconds(aim, start, speeds)
        if start < self.free_at:
            start = self.free_at
            end = start + self.seconds(aim, start, speeds)
        self._moves.append(_Move(start, end, aim))
        return start
