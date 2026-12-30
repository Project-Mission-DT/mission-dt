"""Writes the record of a mission while it runs (ADR 0009).

The vehicles and the core only put their messages in a queue. One thread
turns them into JSON and writes the file, so the loops of the mission do
not wait for the disk. The file grows in blocks of about 64 KiB: when the
program is interrupted, everything but the last block can still be read.
"""

from __future__ import annotations

import json
import threading
import time
from collections import deque
from collections.abc import Mapping
from dataclasses import asdict
from pathlib import Path
from types import TracebackType
from typing import Any

from mcap.writer import CompressionType, Writer

from .format import (
    COMMAND,
    EVENT,
    EVENT_END,
    EVENT_START,
    HEADER,
    JSON_SCHEMAS,
    MISSION_FILE,
    PROFILE,
    TELEMETRY,
    TRUTH,
    RecordHeader,
    TrueState,
    vehicle_topic,
)

BLOCK_BYTES = 64 * 1024
PERIOD_S = 0.2


class MissionRecorder:
    """Record of one mission; use it in a ``with`` block.

    The methods may be called from any thread. Each one must get a new
    dictionary, which nobody changes afterwards.
    """

    def __init__(
        self,
        path: str | Path,
        header: RecordHeader,
        mission_text: str = "",
        attachments: Mapping[str, str] | None = None,
    ) -> None:
        self.path = Path(path)
        self.header = header
        self._queue: deque[tuple[str, str, float, Any]] = deque()
        self._channels: dict[str, int] = {}
        self._error: Exception | None = None
        self._closed = False
        self._stop = threading.Event()
        self._file = self.path.open("xb")  # never replaces a record
        self._writer = Writer(
            self._file,
            chunk_size=BLOCK_BYTES,
            compression=CompressionType.ZSTD,
            enable_data_crcs=True,
        )
        self._writer.start(profile=PROFILE, library="mission-dt")
        self._writer.add_metadata(HEADER, {"json": header.to_json()})
        texts = {MISSION_FILE: mission_text} if mission_text else {}
        for name, text in {**texts, **(attachments or {})}.items():
            self._writer.add_attachment(
                create_time=0,
                log_time=0,
                name=name,
                media_type=f"application/{name.rpartition('.')[2]}",
                data=text.encode("utf-8"),
            )
        self._schemas = {
            kind: self._writer.register_schema(
                f"mission-dt/{kind}",
                "jsonschema",
                json.dumps(schema).encode("utf-8"),
            )
            for kind, schema in JSON_SCHEMAS.items()
        }
        self._file.flush()
        self._thread = threading.Thread(
            target=self._run, name="mission-recorder", daemon=True
        )
        self._thread.start()

    def start(self, t0: float) -> None:
        """Mark the start of the mission: its instant zero."""
        self.event(EVENT_START, t0)

    def telemetry(self, vehicle: str, body: dict[str, Any]) -> None:
        """Keep a telemetry message, before any fault or loss."""
        self._put(TELEMETRY, vehicle, body["t_pub"], body)

    def truth(self, vehicle: str, state: TrueState) -> None:
        """Keep the true state of a simulated vehicle."""
        self._put(TRUTH, vehicle, state.t, state)

    def command(self, vehicle: str, body: dict[str, Any]) -> None:
        """Keep a command of the core, before any loss."""
        self._put(COMMAND, vehicle, body["t_pub"], body)

    def event(
        self, name: str, t: float, data: Mapping[str, Any] | None = None
    ) -> None:
        """Keep an event of the mission, such as a violation on purpose."""
        body = {"t": t, "name": name, "data": dict(data or {})}
        self._put(EVENT, "", t, body)

    def close(self) -> None:
        """Write what is left and finish the file.

        Raises the error that stopped the writing, if there was one.
        """
        if not self._closed:
            self.event(EVENT_END, time.time())
            self._closed = True
            self._stop.set()
            self._thread.join()
            try:
                if self._error is None:
                    self._writer.finish()  # type: ignore[no-untyped-call]
            finally:
                self._file.close()
        if self._error is not None:
            raise RuntimeError(
                f"the record {self.path.name} is incomplete"
            ) from self._error

    def __enter__(self) -> MissionRecorder:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self.close()

    def _put(self, kind: str, vehicle: str, t: float, body: Any) -> None:
        if self._closed:
            raise ValueError("the record is closed")
        self._queue.append((kind, vehicle, t, body))

    def _run(self) -> None:
        try:
            while not self._stop.wait(PERIOD_S):
                self._drain()
            self._drain()
        except Exception as exc:  # given to the caller by close()
            self._error = exc

    def _drain(self) -> None:
        while self._queue:
            self._write(*self._queue.popleft())
        self._file.flush()

    def _write(self, kind: str, vehicle: str, t: float, body: Any) -> None:
        topic = vehicle_topic(vehicle, kind) if vehicle else kind
        channel = self._channels.get(topic)
        if channel is None:
            channel = self._writer.register_channel(
                topic, "json", self._schemas[kind]
            )
            self._channels[topic] = channel
        if isinstance(body, TrueState):
            body = asdict(body)
        stamp = max(0, round(t * 1e9))
        self._writer.add_message(
            channel_id=channel,
            log_time=stamp,
            publish_time=stamp,
            data=json.dumps(body, allow_nan=False).encode("utf-8"),
            sequence=int(body.get("seq", 0)),
        )
