"""Applies links and faults to a finished record (ADR 0009).

One mission can be judged many times: under other losses, delays,
outages and faults, without running it again. Only the telemetry goes
through the links here. The commands stay as they were, because they
already moved the vehicles.
"""

from __future__ import annotations

from dataclasses import dataclass
from operator import attrgetter
from typing import Any

from ..link import LinkConfig
from .format import RecordError
from .reader import MissionRecord


@dataclass(frozen=True)
class Received:
    """One telemetry message as the ground received it."""

    vehicle: str
    seq: int
    t_sent: float
    t_arrival: float
    body: dict[str, Any]


def received(
    record: MissionRecord, config: LinkConfig, seed: int | None
) -> list[Received]:
    """Messages that arrive, sorted by arrival.

    The losses, windows, faults and planned delays are those of a run
    with the same configuration and seed. A run hands the delayed
    messages over with its own small lateness, which is not repeated.
    """
    t0 = record.t0
    arrived: list[Received] = []
    for index, (vehicle, bodies) in enumerate(record.telemetry.items()):
        link = config.for_vehicle(index, vehicle, seed)
        if link is not None:
            # The offline copy hands nothing over, so it needs no thread:
            # only the instant zero is set.
            link.set_origin(t0)
        for body in bodies:
            t_sent = float(body["t_pub"])
            sent, delay_s = body, 0.0
            if link is not None:
                sent = link.reported(body)
                fate, _ = link.plan_up(int(body["seq"]), link.t_rel(t_sent))
                if not fate.delivered:
                    continue
                delay_s = fate.delay_ms / 1e3
            arrived.append(
                Received(
                    vehicle, int(body["seq"]), t_sent, t_sent + delay_s, sent
                )
            )
        if link is not None and link.up.errors:
            raise RecordError(
                f"{vehicle}: the trace is shorter than the mission"
            )
    return sorted(arrived, key=attrgetter("t_arrival", "vehicle", "seq"))
