"""Reads the record of a mission, complete or interrupted (ADR 0009)."""

from __future__ import annotations

import json
import struct
from dataclasses import dataclass, field
from operator import attrgetter, itemgetter
from pathlib import Path
from typing import Any

from mcap.exceptions import McapError
from mcap.records import Attachment, Channel, Footer, Message, Metadata
from mcap.stream_reader import StreamReader

from .format import (
    EVENT,
    EVENT_START,
    HEADER,
    MISSION_FILE,
    TELEMETRY,
    TRUTH,
    RecordError,
    RecordHeader,
    TrueState,
    split_topic,
)

Body = dict[str, Any]


@dataclass
class MissionRecord:
    """Content of a record.

    Messages are grouped by vehicle, in the order of the header, and
    sorted by ``seq`` or by time. ``complete`` is false when the file ends
    before its last mark, because the program was interrupted.
    ``attachments`` holds the other texts of the file, such as the planned
    tracks and the scenario.
    """

    header: RecordHeader
    mission_text: str = ""
    telemetry: dict[str, list[Body]] = field(default_factory=dict)
    commands: dict[str, list[Body]] = field(default_factory=dict)
    truth: dict[str, list[TrueState]] = field(default_factory=dict)
    events: list[Body] = field(default_factory=list)
    attachments: dict[str, str] = field(default_factory=dict)
    complete: bool = False

    @property
    def t0(self) -> float:
        """Unix time of the start of the mission."""
        for event in self.events:
            if event["name"] == EVENT_START:
                return float(event["t"])
        raise RecordError("the record does not say when the mission started")


def load_record(path: str | Path) -> MissionRecord:
    """Read a record.

    An interrupted file gives everything up to the interruption, with
    ``complete`` false. Raises :class:`RecordError` when the file is
    damaged in another way, or ends before the header.
    """
    record: MissionRecord | None = None
    attachments: dict[str, str] = {}
    topics: dict[int, tuple[str, str]] = {}
    messages: list[tuple[str, str, Body]] = []
    complete = False
    with Path(path).open("rb") as file:
        items = StreamReader(file, validate_crcs=True).records
        while True:
            try:
                item = next(items, None)
            except (McapError, struct.error) as exc:
                if file.read(1):
                    raise RecordError(f"damaged record: {exc!r}") from exc
                break  # nothing after it: the file was interrupted here
            except Exception as exc:
                raise RecordError(f"damaged record: {exc!r}") from exc
            match item:
                case None:
                    break
                case Metadata(name=name, metadata=data) if name == HEADER:
                    header = RecordHeader.from_json(data["json"])
                    record = MissionRecord(header)
                case Attachment(name=name, data=text):
                    attachments[name] = text.decode("utf-8")
                case Channel(id=number, topic=topic):
                    topics[number] = split_topic(topic)
                case Message(channel_id=number, data=data):
                    messages.append((*topics[number], json.loads(data)))
                case Footer():
                    complete = True
    if record is None:
        raise RecordError("no header: not a record, or cut at its start")
    record.mission_text = attachments.pop(MISSION_FILE, "")
    record.attachments = attachments
    record.complete = complete
    _group(record, messages)
    return record


def _group(
    record: MissionRecord, messages: list[tuple[str, str, Body]]
) -> None:
    for vehicle in record.header.vehicles:
        record.telemetry[vehicle] = []
        record.commands[vehicle] = []
        record.truth[vehicle] = []
    for vehicle, kind, body in messages:
        if kind == EVENT:
            record.events.append(body)
            continue
        if vehicle not in record.header.vehicles:
            raise RecordError(f"vehicle {vehicle} is not in the header")
        if kind == TRUTH:
            record.truth[vehicle].append(TrueState(**body))
        elif kind == TELEMETRY:
            record.telemetry[vehicle].append(body)
        else:
            record.commands[vehicle].append(body)
    for vehicle in record.header.vehicles:
        record.telemetry[vehicle].sort(key=itemgetter("seq"))
        record.commands[vehicle].sort(key=itemgetter("seq"))
        record.truth[vehicle].sort(key=attrgetter("t"))
    record.events.sort(key=itemgetter("t"))
