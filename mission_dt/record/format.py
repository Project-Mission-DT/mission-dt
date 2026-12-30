"""What the record of a mission holds (ADR 0009).

A record is one MCAP file per mission. MCAP is an open format for logs
with many sources; every message here is JSON, so other tools can read
it too. ``doc/mission-record.md`` describes the file.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from typing import Any

SCHEMA = 1
"""Version of the content; it changes when a reader must change."""

PROFILE = "mission-dt"
HEADER = "mission-dt-record"
MISSION_FILE = "mission.toml"
TRACKS_FILE = "tracks.toml"
SCENARIO_FILE = "scenario.json"

TELEMETRY = "telemetry"
TRUTH = "truth"
COMMAND = "command"
EVENT = "event"
VEHICLE_KINDS = (TELEMETRY, TRUTH, COMMAND)

EVENT_START = "start"
EVENT_END = "end"
EVENT_ENVIRONMENT = "environment"
"""What acts on a vehicle from now on: see ``mission_dt.sitl.environment``."""


class RecordError(ValueError):
    """Raised when a file is not a usable record."""


@dataclass(frozen=True)
class TrueState:
    """State of a simulated vehicle, not an estimate, at time ``t``.

    ``t`` is Unix time; latitude and longitude are in degrees, the
    altitude in metres above the mission's reference, ``yaw`` in radians
    clockwise from north, and the velocities in m/s. ``roll`` and
    ``pitch`` are in radians, None in the records made before X1b.
    """

    t: float
    lat: float
    lon: float
    alt: float
    yaw: float
    v_east: float
    v_north: float
    v_up: float
    signals: Mapping[str, float] = field(default_factory=dict)
    roll: float | None = None
    pitch: float | None = None


@dataclass(frozen=True)
class RecordHeader:
    """What produced the record.

    ``vehicles`` maps each vehicle to its domain and kind, in the order
    in which the trial created them: the fate of a message depends on the
    position of its vehicle in it (ADR 0006). ``conditions`` holds the
    links and faults of the run as declared; the telemetry of the record
    is the one before them. ``code`` is the commit of the program.
    """

    mission_id: str
    mission_digest: str
    seed: int | None
    vehicles: Mapping[str, Mapping[str, str]]
    conditions: Mapping[str, Any] = field(default_factory=dict)
    code: Mapping[str, Any] = field(default_factory=dict)
    schema: int = SCHEMA

    def to_json(self) -> str:
        """Header as JSON text; the order of the vehicles is kept."""
        return json.dumps(asdict(self), ensure_ascii=False, allow_nan=False)

    @staticmethod
    def from_json(text: str) -> RecordHeader:
        """Read a header, or raise :class:`RecordError`."""
        try:
            data = json.loads(text)
            schema = data["schema"]
        except (ValueError, KeyError, TypeError) as exc:
            raise RecordError(f"unreadable header: {exc!r}") from exc
        if schema != SCHEMA:
            raise RecordError(
                f"the record has version {schema}; this program reads {SCHEMA}"
            )
        try:
            return RecordHeader(**data)
        except TypeError as exc:
            raise RecordError(f"unexpected header: {exc}") from exc


def vehicle_topic(vehicle: str, kind: str) -> str:
    """Topic of one kind of message of one vehicle."""
    return f"vehicles/{vehicle}/{kind}"


def split_topic(topic: str) -> tuple[str, str]:
    """Vehicle and kind of a topic; the vehicle is empty for events."""
    if topic == EVENT:
        return "", EVENT
    head, _, rest = topic.partition("/")
    vehicle, _, kind = rest.rpartition("/")
    if head != "vehicles" or not vehicle or kind not in VEHICLE_KINDS:
        raise RecordError(f"unknown topic: {topic}")
    return vehicle, kind


_NUMBER = {"type": "number"}

JSON_SCHEMAS: dict[str, dict[str, Any]] = {
    TELEMETRY: {
        "type": "object",
        "description": "Telemetry before faults and links "
        "(doc/asyncapi/mission-dt-mqtt.yaml).",
        "properties": {
            "t_pub": _NUMBER,
            "t_meas": _NUMBER,
            "seq": {"type": "integer"},
        },
        "required": ["t_pub", "t_meas", "seq"],
    },
    TRUTH: {
        "type": "object",
        "description": "True state of a simulated vehicle.",
        "properties": {
            **dict.fromkeys(
                ("t", "lat", "lon", "alt", "yaw", "v_east", "v_north", "v_up"),
                _NUMBER,
            ),
            "signals": {"type": "object", "additionalProperties": _NUMBER},
            "roll": {"type": ["number", "null"]},
            "pitch": {"type": ["number", "null"]},
        },
        "required": ["t", "lat", "lon", "alt"],
    },
    COMMAND: {
        "type": "object",
        "description": "Command of the core, before the links "
        "(doc/asyncapi/mission-dt-mqtt.yaml).",
        "properties": {"t_pub": _NUMBER, "seq": {"type": "integer"}},
        "required": ["t_pub", "seq"],
    },
    EVENT: {
        "type": "object",
        "description": "Start, end and other events of the mission.",
        "properties": {
            "t": _NUMBER,
            "name": {"type": "string"},
            "data": {"type": "object"},
        },
        "required": ["t", "name"],
    },
}
