"""Message-level link emulation and vehicle faults (ADR 0006).

Each vehicle has two links: ``up`` carries its telemetry to the ground
and ``down`` carries the commands of the core to the vehicle. Both are
emulated inside the vehicle's MQTT client, so the core, the broker and
the model see only what the links let through.

The fate of message ``i`` of a link (delivered or lost, and its delay)
comes from two generators, one for losses and one for delays, seeded by
the trial seed, the vehicle and the direction. The index ``i`` is the
message's sequence number, so the fate does not depend on timing and
every method compared on a seed meets the same losses. Time enters only
through outage, partition and fault windows, measured from the start of
the trial.

A link applies, in this order: a silent fault of the vehicle, a
partition, an outage, the loss model, then the delay (plus the age of a
late fault). Messages with a positive delay are handed over by one
delivery thread per vehicle (decision D53); with every delay at zero no
thread is created. Every message leaves a row in the link record
(:func:`records_csv`). The same fates can be applied to a finished record
of a mission (:mod:`mission_dt.record.received`).

The configuration lives in the experiment specification, under
``[parameters.link]`` and ``[[parameters.faults]]``; a parameter or
factor named with a dotted path, such as ``"link.up.delay_ms"``,
overrides one value of the table. ``doc/link-emulation.md`` describes
every field.
"""

from __future__ import annotations

import copy
import csv
import hashlib
import heapq
import io
import itertools
import math
import random
import threading
import time
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .bench.traces import GilbertElliott

UP = "up"
DOWN = "down"
DIRECTIONS = (UP, DOWN)

LOSS_NONE = "none"
LOSS_BERNOULLI = "bernoulli"
LOSS_GILBERT_ELLIOTT = "gilbert_elliott"
LOSS_TRACE = "trace"
LOSS_KINDS = (LOSS_NONE, LOSS_BERNOULLI, LOSS_GILBERT_ELLIOTT, LOSS_TRACE)

FAULT_LATE = "late"
FAULT_FROZEN = "frozen"
FAULT_STUCK = "stuck"
FAULT_SILENT = "silent"
FAULT_KINDS = (FAULT_LATE, FAULT_FROZEN, FAULT_STUCK, FAULT_SILENT)

DELIVERED = "delivered"
CAUSE_SILENT = "silent"
CAUSE_PARTITION = "partition"
CAUSE_OUTAGE = "outage"
CAUSE_LOSS = "loss"
CAUSE_TRACE_END = "trace_end"

RECORD_COLUMNS = (
    "vehicle",
    "direction",
    "index",
    "t_send",
    "t_rel_s",
    "delivered",
    "cause",
    "fault",
    "delay_ms",
    "t_deliver",
)

PROFILE_KEYS = frozenset(
    {
        "loss",
        "p",
        "p_gb",
        "p_bg",
        "loss_good",
        "loss_bad",
        "delay_ms",
        "jitter_ms",
        "outages",
        "trace",
    }
)
WINDOW_KEYS = frozenset({"start_s", "end_s"})
PARTITION_KEYS = frozenset({"vehicles", "start_s", "end_s", "directions"})
FAULT_KEYS = frozenset({"vehicle", "kind", "start_s", "end_s", "age_ms"})
LINK_KEYS = frozenset({UP, DOWN, "partitions"})


class LinkConfigError(ValueError):
    """Raised when a link or fault configuration is invalid."""


@dataclass(frozen=True)
class Window:
    """A time window of a trial, in seconds from its start: [start, end)."""

    start_s: float
    end_s: float = math.inf

    def contains(self, t_rel: float) -> bool:
        """Tell whether ``t_rel`` (seconds from the start) is inside."""
        return self.start_s <= t_rel < self.end_s


@dataclass(frozen=True)
class TraceRow:
    """Fate of one message of a measured trace."""

    delivered: bool
    delay_ms: float


@dataclass(frozen=True)
class LinkProfile:
    """Behaviour of the links of one direction.

    ``loss`` names the loss model: ``none``, ``bernoulli`` (each message
    lost with probability ``p``), ``gilbert_elliott`` (bursts, ``ge``) or
    ``trace`` (row ``i`` of ``trace`` gives the fate of message ``i``).
    Surviving messages take ``delay_ms`` plus a uniform variation in
    [-``jitter_ms``, +``jitter_ms``], cut at zero; a trace gives its own
    delays. Every message sent inside an outage window is lost.
    """

    loss: str = LOSS_NONE
    p: float = 0.0
    ge: GilbertElliott | None = None
    delay_ms: float = 0.0
    jitter_ms: float = 0.0
    outages: tuple[Window, ...] = ()
    trace: tuple[TraceRow, ...] = ()
    trace_file: str = ""

    @property
    def active(self) -> bool:
        """True when the profile changes any message."""
        return (
            self.loss != LOSS_NONE
            or self.delay_ms > 0.0
            or self.jitter_ms > 0.0
            or bool(self.outages)
        )

    @property
    def delays(self) -> bool:
        """True when some message may be delayed."""
        if self.loss == LOSS_TRACE:
            return any(row.delay_ms > 0.0 for row in self.trace)
        return self.delay_ms > 0.0 or self.jitter_ms > 0.0

    @property
    def max_delay_ms(self) -> float:
        """Largest delay the profile can give a message."""
        if self.loss == LOSS_TRACE:
            return max((row.delay_ms for row in self.trace), default=0.0)
        return self.delay_ms + self.jitter_ms


@dataclass(frozen=True)
class Partition:
    """An outage shared by a group of vehicles (indices from 0)."""

    vehicles: tuple[int, ...]
    window: Window
    directions: tuple[str, ...] = DIRECTIONS


@dataclass(frozen=True)
class Fault:
    """A fault of one vehicle (index from 0) during a window.

    ``late``: its telemetry arrives ``age_ms`` later; ``silent``: it sends
    nothing. Two faults repeat the state reported when they began, with
    new ``seq`` and ``t_pub`` (decision D59). ``frozen``: a program sends
    the last sample again, so the measurement time ``t_meas`` stands
    still. ``stuck``: the sensor repeats its value while its clock runs,
    so ``t_meas`` advances and the receiver cannot see the fault.
    """

    vehicle: int
    kind: str
    window: Window
    age_ms: float = 0.0


@dataclass(frozen=True)
class Fate:
    """What a link does with one message."""

    delivered: bool
    cause: str
    delay_ms: float = 0.0


class TraceExhaustedError(RuntimeError):
    """A trace has fewer rows than the messages of the trial."""


def link_seed(
    trial_seed: int | None, vehicle: str, direction: str, stream: str
) -> int | None:
    """Seed of one generator of one link (None: unseeded run).

    Distinct for every trial seed, vehicle, direction and stream (loss or
    delay), and the same on every machine and Python run.
    """
    if trial_seed is None:
        return None
    text = f"mission-dt/link/{trial_seed}/{vehicle}/{direction}/{stream}"
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


class Link:
    """One direction of the link of one vehicle: fates and record."""

    def __init__(
        self,
        vehicle: str,
        direction: str,
        profile: LinkProfile,
        seed: int | None,
        partitions: Sequence[Window] = (),
    ) -> None:
        if direction not in DIRECTIONS:
            raise ValueError(f"direction must be one of {DIRECTIONS}")
        self.vehicle = vehicle
        self.direction = direction
        self.profile = profile
        self.partitions = tuple(partitions)
        self._loss_rng = random.Random(
            link_seed(seed, vehicle, direction, "loss")
        )
        self._delay_rng = random.Random(
            link_seed(seed, vehicle, direction, "delay")
        )
        self._ge_bad: bool | None = None
        self._drawn: list[tuple[bool, float]] = []
        self._lock = threading.Lock()
        self.rows: list[list[Any]] = []
        self.errors = 0

    @property
    def active(self) -> bool:
        """True when the link changes any message."""
        return self.profile.active or bool(self.partitions)

    def _next_draw(self) -> tuple[bool, float]:
        """Loss-model outcome and delay of the next message index."""
        prof = self.profile
        if prof.loss == LOSS_TRACE:
            i = len(self._drawn)
            if i >= len(prof.trace):
                raise TraceExhaustedError(
                    f"{self.vehicle}/{self.direction}: trace "
                    f"{prof.trace_file or '(inline)'} has {len(prof.trace)} "
                    f"rows, message {i + 1} needs more"
                )
            row = prof.trace[i]
            return (not row.delivered, row.delay_ms)
        lost = False
        if prof.loss == LOSS_BERNOULLI:
            lost = self._loss_rng.random() < prof.p
        elif prof.loss == LOSS_GILBERT_ELLIOTT and prof.ge is not None:
            ge = prof.ge
            if self._ge_bad is None:
                self._ge_bad = self._loss_rng.random() < ge.stationary_bad
            p_loss = ge.loss_bad if self._ge_bad else ge.loss_good
            lost = self._loss_rng.random() < p_loss
            if self._ge_bad:
                self._ge_bad = self._loss_rng.random() >= ge.p_bg
            else:
                self._ge_bad = self._loss_rng.random() < ge.p_gb
        delay = prof.delay_ms
        if prof.jitter_ms > 0.0:
            delay += self._delay_rng.uniform(-prof.jitter_ms, prof.jitter_ms)
        return (lost, max(0.0, delay))

    def base_fate(self, index: int) -> tuple[bool, float]:
        """Loss-model outcome and delay of message ``index`` (from 1).

        Fates are drawn in index order and kept, so asking in any order,
        or twice, gives the same answer.
        """
        if index < 1:
            raise ValueError(f"message index must be >= 1: {index}")
        with self._lock:
            while len(self._drawn) < index:
                self._drawn.append(self._next_draw())
            return self._drawn[index - 1]

    def fate(
        self,
        index: int,
        t_rel: float,
        extra_delay_ms: float = 0.0,
        silenced: bool = False,
    ) -> Fate:
        """Fate of message ``index`` sent ``t_rel`` seconds into the trial.

        The loss and delay of the index are drawn even when a window or a
        fault decides the fate, so the other messages keep theirs.
        """
        try:
            lost, delay = self.base_fate(index)
        except TraceExhaustedError:
            with self._lock:
                self.errors += 1
            return Fate(False, CAUSE_TRACE_END)
        if silenced:
            return Fate(False, CAUSE_SILENT)
        if any(w.contains(t_rel) for w in self.partitions):
            return Fate(False, CAUSE_PARTITION)
        if any(w.contains(t_rel) for w in self.profile.outages):
            return Fate(False, CAUSE_OUTAGE)
        if lost:
            return Fate(False, CAUSE_LOSS)
        return Fate(True, DELIVERED, delay + extra_delay_ms)

    def record(
        self,
        index: int,
        t_send: float,
        t_rel: float,
        fate: Fate,
        fault: str = "",
    ) -> list[Any]:
        """Add the row of one message to the record and return it."""
        row: list[Any] = [
            self.vehicle,
            self.direction,
            index,
            round(t_send, 6),
            round(t_rel, 6),
            1 if fate.delivered else 0,
            fate.cause,
            fault,
            round(fate.delay_ms, 3),
            "",
        ]
        with self._lock:
            self.rows.append(row)
        return row

    def mark_delivered(self, row: list[Any], t_deliver: float) -> None:
        """Write the time at which a recorded message was handed over."""
        with self._lock:
            row[9] = round(t_deliver, 6)


class DelayLine:
    """Hands over callables at their due time, from one thread.

    ``close`` waits until every pending callable has run. A callable that
    raises is counted in ``errors`` and the line goes on.
    """

    def __init__(self, name: str = "delay-line") -> None:
        self._heap: list[tuple[float, int, Callable[[], None]]] = []
        self._order = itertools.count()
        self._cv = threading.Condition()
        self._closing = False
        self.errors: list[str] = []
        self.handed_over = 0
        self._thread = threading.Thread(
            target=self._run, name=name, daemon=True
        )
        self._thread.start()

    def submit(self, due: float, func: Callable[[], None]) -> bool:
        """Run ``func`` at ``due`` (``time.monotonic`` seconds).

        Returns False, and drops ``func``, once the line is closing.
        """
        with self._cv:
            if self._closing:
                return False
            heapq.heappush(self._heap, (due, next(self._order), func))
            self._cv.notify()
            return True

    @property
    def pending(self) -> int:
        """Number of callables waiting for their due time."""
        with self._cv:
            return len(self._heap)

    def _run(self) -> None:
        while True:
            with self._cv:
                while True:
                    if self._heap:
                        wait = self._heap[0][0] - time.monotonic()
                        if wait <= 0.0:
                            _, _, func = heapq.heappop(self._heap)
                            break
                        self._cv.wait(wait)
                    elif self._closing:
                        return
                    else:
                        self._cv.wait()
            try:
                func()
                self.handed_over += 1
            except Exception as exc:  # counted, the line goes on
                self.errors.append(repr(exc))

    def close(self, timeout_s: float | None = None) -> bool:
        """Stop taking callables, run the pending ones and stop.

        Returns True when the thread ended within ``timeout_s``.
        """
        with self._cv:
            self._closing = True
            self._cv.notify()
        self._thread.join(timeout_s)
        return not self._thread.is_alive()


class VehicleLink:
    """Both links and the faults of one vehicle, used by its client."""

    def __init__(
        self,
        vehicle: str,
        up: Link,
        down: Link,
        faults: Sequence[Fault] = (),
        clock: Callable[[], float] = time.time,
    ) -> None:
        self.vehicle = vehicle
        self.up = up
        self.down = down
        self.faults = tuple(faults)
        self._clock = clock
        self._t0: float | None = None
        self._closed = False
        self._line: DelayLine | None = None
        self._start_lock = threading.Lock()
        self._held: dict[str, Any] | None = None

    @property
    def delivery_thread(self) -> bool:
        """True once the vehicle's delivery thread exists."""
        return self._line is not None

    @property
    def delays(self) -> bool:
        """True when some message of this vehicle may be delayed."""
        return (
            self.up.profile.delays
            or self.down.profile.delays
            or any(f.kind == FAULT_LATE for f in self.faults)
        )

    @property
    def max_delay_ms(self) -> float:
        """Largest delay any message of this vehicle can take."""
        late = max(
            (f.age_ms for f in self.faults if f.kind == FAULT_LATE),
            default=0.0,
        )
        return max(
            self.up.profile.max_delay_ms + late,
            self.down.profile.max_delay_ms,
        )

    def start(self, t0: float | None = None) -> None:
        """Set the start of the trial (``time.time``) and the thread.

        Called once by the trial function before the vehicles start;
        without it, the first message sets the start.
        """
        with self._start_lock:
            if self._t0 is None:
                self._t0 = self._clock() if t0 is None else t0
            if self._line is None and self.delays:
                self._line = DelayLine(f"link-{self.vehicle}")

    def set_origin(self, t0: float) -> None:
        """Set the start of the trial only; nothing will be handed over."""
        self._t0 = t0

    def t_rel(self, now: float) -> float:
        """Seconds from the start of the trial to ``now``."""
        if self._t0 is None:
            self.start(now)
        assert self._t0 is not None
        return now - self._t0

    def _active_faults(self, kind: str, t_rel: float) -> list[Fault]:
        return [
            f
            for f in self.faults
            if f.kind == kind and f.window.contains(t_rel)
        ]

    def reported(self, body: dict[str, Any]) -> dict[str, Any]:
        """Telemetry the vehicle sends in place of what it measured.

        Called once per message, in order. Only a frozen or a stuck fault
        changes the message (see :class:`Fault`).
        """
        if not self.faults:
            return body
        t_rel = self.t_rel(float(body["t_pub"]))
        stuck = self._active_faults(FAULT_STUCK, t_rel)
        if not stuck and not self._active_faults(FAULT_FROZEN, t_rel):
            self._held = None
            return body
        if self._held is None:
            self._held = body
        fresh = ["t_pub", "seq"] + (["t_meas"] if stuck else [])
        return {**self._held, **{key: body[key] for key in fresh}}

    def plan_up(self, index: int, t_rel: float) -> tuple[Fate, str]:
        """Fate of telemetry message ``index`` and the fault behind it.

        Used when the vehicle sends the message, and again when the links
        are applied to a finished record (:mod:`mission_dt.record`).
        """
        silent = bool(self._active_faults(FAULT_SILENT, t_rel))
        late = self._active_faults(FAULT_LATE, t_rel)
        extra = sum(f.age_ms for f in late)
        fate = self.up.fate(index, t_rel, extra, silent)
        if silent:
            fault = FAULT_SILENT
        elif late:
            fault = FAULT_LATE
        elif self._active_faults(FAULT_STUCK, t_rel):
            fault = FAULT_STUCK
        elif self._active_faults(FAULT_FROZEN, t_rel):
            fault = FAULT_FROZEN
        else:
            fault = ""
        return fate, fault

    def send_up(
        self,
        index: int,
        deliver: Callable[[], None],
        now: float | None = None,
    ) -> bool:
        """Pass telemetry message ``index``; ``deliver`` publishes it.

        ``now`` is the sending time, by default the clock. Returns True
        when the message is delivered or on its way.
        """
        if self._closed:
            return False
        if now is None:
            now = self._clock()
        t_rel = self.t_rel(now)
        fate, fault = self.plan_up(index, t_rel)
        row = self.up.record(index, now, t_rel, fate, fault)
        return self._dispatch(self.up, fate, row, deliver)

    def receive_down(self, index: int, deliver: Callable[[], None]) -> bool:
        """Pass command ``index``; ``deliver`` applies it in the vehicle.

        Returns True when the command is delivered or on its way. After
        :meth:`close` nothing is passed or recorded.
        """
        if self._closed:
            return False
        now = self._clock()
        t_rel = self.t_rel(now)
        fate = self.down.fate(index, t_rel)
        row = self.down.record(index, now, t_rel, fate)
        return self._dispatch(self.down, fate, row, deliver)

    def _dispatch(
        self,
        link: Link,
        fate: Fate,
        row: list[Any],
        deliver: Callable[[], None],
    ) -> bool:
        if not fate.delivered:
            return False

        def hand_over() -> None:
            link.mark_delivered(row, self._clock())
            deliver()

        if fate.delay_ms <= 0.0:
            hand_over()
            return True
        if self._line is None:
            self.start()
        assert self._line is not None
        due = time.monotonic() + fate.delay_ms / 1000.0
        return self._line.submit(due, hand_over)

    def close(self) -> bool:
        """Stop passing messages and hand over the ones on their way.

        Returns True when every pending message was handed over.
        """
        self._closed = True
        if self._line is None:
            return True
        return self._line.close(self.max_delay_ms / 1000.0 + 2.0)

    @property
    def errors(self) -> int:
        """Messages a trace could not cover and failed hand-overs."""
        line_errors = len(self._line.errors) if self._line else 0
        return self.up.errors + self.down.errors + line_errors

    def rows(self) -> list[list[Any]]:
        """Record rows of both links: up first, then down."""
        return [list(r) for r in self.up.rows] + [
            list(r) for r in self.down.rows
        ]


@dataclass(frozen=True)
class LinkConfig:
    """Links and faults of every vehicle of a trial."""

    up: LinkProfile = LinkProfile()
    down: LinkProfile = LinkProfile()
    partitions: tuple[Partition, ...] = ()
    faults: tuple[Fault, ...] = ()

    @property
    def active(self) -> bool:
        """True when any vehicle's messages may change."""
        return (
            self.up.active
            or self.down.active
            or bool(self.partitions)
            or bool(self.faults)
        )

    def for_vehicle(
        self,
        index: int,
        vehicle: str,
        seed: int | None,
        clock: Callable[[], float] = time.time,
    ) -> VehicleLink | None:
        """Links of vehicle ``index`` (from 0), or None when untouched.

        None means the vehicle's client runs exactly as without links.
        """
        windows = {
            d: [
                p.window
                for p in self.partitions
                if index in p.vehicles and d in p.directions
            ]
            for d in DIRECTIONS
        }
        faults = [f for f in self.faults if f.vehicle == index]
        up = Link(vehicle, UP, self.up, seed, windows[UP])
        down = Link(vehicle, DOWN, self.down, seed, windows[DOWN])
        if not (up.active or down.active or faults):
            return None
        return VehicleLink(vehicle, up, down, faults, clock)


def records_csv(rows: Iterable[Sequence[Any]]) -> str:
    """Return the link record as CSV text, header first (``links.csv``)."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(RECORD_COLUMNS)
    for row in rows:
        writer.writerow(row)
    return buf.getvalue()


def load_trace(path: str | Path) -> tuple[TraceRow, ...]:
    """Read a measured trace: CSV with ``delivered`` and ``delay_ms``.

    Row ``i`` gives the fate of message ``i`` of the link, in sending
    order (ADR 0006).
    """
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise LinkConfigError(f"cannot read trace {path}: {exc}") from exc
    reader = csv.DictReader(io.StringIO(text))
    fields = set(reader.fieldnames or ())
    if not {"delivered", "delay_ms"} <= fields:
        raise LinkConfigError(
            f"trace {path} needs the columns delivered and delay_ms"
        )
    rows = []
    for n, item in enumerate(reader, start=2):
        delivered = (item.get("delivered") or "").strip()
        if delivered not in ("0", "1"):
            raise LinkConfigError(f"trace {path}, line {n}: delivered 0/1")
        try:
            delay = float(item.get("delay_ms") or "")
        except ValueError as exc:
            raise LinkConfigError(
                f"trace {path}, line {n}: delay_ms must be a number"
            ) from exc
        if not math.isfinite(delay) or delay < 0.0:
            raise LinkConfigError(f"trace {path}, line {n}: delay_ms >= 0")
        rows.append(TraceRow(delivered == "1", delay))
    if not rows:
        raise LinkConfigError(f"trace {path} has no rows")
    return tuple(rows)


def parse_link_config(params: Mapping[str, Any]) -> LinkConfig:
    """Build the link configuration of one trial from its parameters.

    Reads ``params["link"]`` (the ``[parameters.link]`` table),
    ``params["faults"]`` and every key of the form ``link.<up|down>.<key>``.
    Vehicle indices are checked against ``params["n_agents"]`` when it is
    given. Raises :class:`LinkConfigError` on anything unknown or invalid.
    """
    table = _merged_table(params)
    unknown = set(table) - LINK_KEYS
    if unknown:
        raise LinkConfigError(f"unknown keys in link: {sorted(unknown)}")
    n_vehicles = params.get("n_agents")
    if n_vehicles is not None:
        n_vehicles = _int(n_vehicles, "n_agents", minimum=0)
    up = _profile(table.get(UP, {}), f"link.{UP}")
    down = _profile(table.get(DOWN, {}), f"link.{DOWN}")
    partitions = tuple(
        _partition(item, n_vehicles)
        for item in _list(table.get("partitions", []), "link.partitions")
    )
    faults = tuple(
        _fault(item, n_vehicles)
        for item in _list(params.get("faults", []), "faults")
    )
    return LinkConfig(up, down, partitions, faults)


def _merged_table(params: Mapping[str, Any]) -> dict[str, Any]:
    base = params.get("link", {})
    if not isinstance(base, Mapping):
        raise LinkConfigError("link must be a table")
    table: dict[str, Any] = copy.deepcopy(dict(base))
    for key, value in params.items():
        if not isinstance(key, str) or not key.startswith("link."):
            continue
        parts = key.split(".")
        if len(parts) != 3 or parts[1] not in DIRECTIONS:
            raise LinkConfigError(
                f"{key}: a dotted link key must be link.up.<key> or "
                "link.down.<key>"
            )
        direction = table.setdefault(parts[1], {})
        if not isinstance(direction, dict):
            raise LinkConfigError(f"link.{parts[1]} must be a table")
        direction[parts[2]] = value
    return table


def _number(value: Any, where: str, minimum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise LinkConfigError(f"{where} must be a number")
    number = float(value)
    if not math.isfinite(number):
        raise LinkConfigError(f"{where} must be finite")
    if minimum is not None and number < minimum:
        raise LinkConfigError(f"{where} must be >= {minimum:g}")
    return number


def _probability(value: Any, where: str) -> float:
    number = _number(value, where)
    if not 0.0 <= number <= 1.0:
        raise LinkConfigError(f"{where} must be a probability in [0, 1]")
    return number


def _int(value: Any, where: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise LinkConfigError(f"{where} must be an integer")
    if value < minimum:
        raise LinkConfigError(f"{where} must be >= {minimum}")
    return value


def _list(value: Any, where: str) -> list[Any]:
    if not isinstance(value, list):
        raise LinkConfigError(f"{where} must be a list of tables")
    return value


def _table(value: Any, where: str, keys: frozenset[str]) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise LinkConfigError(f"{where} must be a table")
    unknown = set(value) - keys
    if unknown:
        raise LinkConfigError(f"unknown keys in {where}: {sorted(unknown)}")
    return value


def _window(item: Mapping[str, Any], where: str, open_end: bool) -> Window:
    if "start_s" not in item:
        raise LinkConfigError(f"{where} needs start_s")
    start = _number(item["start_s"], f"{where}.start_s", minimum=0.0)
    if "end_s" in item:
        end = _number(item["end_s"], f"{where}.end_s")
    elif open_end:
        end = math.inf
    else:
        raise LinkConfigError(f"{where} needs end_s")
    if end <= start:
        raise LinkConfigError(f"{where}: end_s must be after start_s")
    return Window(start, end)


def _profile(value: Any, where: str) -> LinkProfile:
    item = _table(value, where, PROFILE_KEYS)
    loss = item.get("loss", LOSS_NONE)
    if loss not in LOSS_KINDS:
        raise LinkConfigError(f"{where}.loss must be one of {LOSS_KINDS}")
    keys = set(item)
    ge_keys = {"p_gb", "p_bg", "loss_good", "loss_bad"}
    if "p" in keys and loss != LOSS_BERNOULLI:
        raise LinkConfigError(f"{where}.p is only for loss = bernoulli")
    if keys & ge_keys and loss != LOSS_GILBERT_ELLIOTT:
        raise LinkConfigError(
            f"{where}: {sorted(keys & ge_keys)} are only for "
            "loss = gilbert_elliott"
        )
    if "trace" in keys and loss != LOSS_TRACE:
        raise LinkConfigError(f"{where}.trace is only for loss = trace")
    p = 0.0
    ge = None
    trace: tuple[TraceRow, ...] = ()
    trace_file = ""
    if loss == LOSS_BERNOULLI:
        if "p" not in item:
            raise LinkConfigError(f"{where}: loss = bernoulli needs p")
        p = _probability(item["p"], f"{where}.p")
    elif loss == LOSS_GILBERT_ELLIOTT:
        for key in ("p_gb", "p_bg"):
            if key not in item:
                raise LinkConfigError(
                    f"{where}: loss = gilbert_elliott needs {key}"
                )
        try:
            ge = GilbertElliott(
                p_gb=_probability(item["p_gb"], f"{where}.p_gb"),
                p_bg=_probability(item["p_bg"], f"{where}.p_bg"),
                loss_good=_probability(
                    item.get("loss_good", 0.0), f"{where}.loss_good"
                ),
                loss_bad=_probability(
                    item.get("loss_bad", 1.0), f"{where}.loss_bad"
                ),
            )
        except ValueError as exc:
            raise LinkConfigError(f"{where}: {exc}") from exc
    elif loss == LOSS_TRACE:
        if not isinstance(item.get("trace"), str) or not item["trace"]:
            raise LinkConfigError(f"{where}: loss = trace needs trace")
        if "delay_ms" in keys or "jitter_ms" in keys:
            raise LinkConfigError(
                f"{where}: a trace gives its own delays; remove delay_ms "
                "and jitter_ms"
            )
        trace_file = str(item["trace"])
        trace = load_trace(trace_file)
    delay = _number(item.get("delay_ms", 0.0), f"{where}.delay_ms", 0.0)
    jitter = _number(item.get("jitter_ms", 0.0), f"{where}.jitter_ms", 0.0)
    outages = tuple(
        _window(
            _table(w, f"{where}.outages", WINDOW_KEYS),
            f"{where}.outages",
            open_end=False,
        )
        for w in _list(item.get("outages", []), f"{where}.outages")
    )
    return LinkProfile(
        loss=loss,
        p=p,
        ge=ge,
        delay_ms=delay,
        jitter_ms=jitter,
        outages=outages,
        trace=trace,
        trace_file=trace_file,
    )


def _vehicle(value: Any, where: str, n_vehicles: int | None) -> int:
    index = _int(value, where)
    if n_vehicles is not None and index >= n_vehicles:
        raise LinkConfigError(
            f"{where}: vehicle {index} does not exist (n_agents = "
            f"{n_vehicles}, indices from 0)"
        )
    return index


def _partition(value: Any, n_vehicles: int | None) -> Partition:
    where = "link.partitions"
    item = _table(value, where, PARTITION_KEYS)
    vehicles_raw = item.get("vehicles")
    if not isinstance(vehicles_raw, list) or not vehicles_raw:
        raise LinkConfigError(f"{where}.vehicles must be a non-empty list")
    vehicles = tuple(
        _vehicle(v, f"{where}.vehicles", n_vehicles) for v in vehicles_raw
    )
    directions_raw = item.get("directions", list(DIRECTIONS))
    if (
        not isinstance(directions_raw, list)
        or not directions_raw
        or any(d not in DIRECTIONS for d in directions_raw)
    ):
        raise LinkConfigError(
            f"{where}.directions must list some of {DIRECTIONS}"
        )
    return Partition(
        vehicles=vehicles,
        window=_window(item, where, open_end=False),
        directions=tuple(dict.fromkeys(directions_raw)),
    )


def _fault(value: Any, n_vehicles: int | None) -> Fault:
    where = "faults"
    item = _table(value, where, FAULT_KEYS)
    if "vehicle" not in item:
        raise LinkConfigError(f"{where}: each fault needs vehicle")
    vehicle = _vehicle(item["vehicle"], f"{where}.vehicle", n_vehicles)
    kind = item.get("kind")
    if kind not in FAULT_KINDS:
        raise LinkConfigError(f"{where}.kind must be one of {FAULT_KINDS}")
    age = 0.0
    if kind == FAULT_LATE:
        if "age_ms" not in item:
            raise LinkConfigError(f"{where}: a late fault needs age_ms")
        age = _number(item["age_ms"], f"{where}.age_ms")
        if age <= 0.0:
            raise LinkConfigError(f"{where}.age_ms must be > 0")
    elif "age_ms" in item:
        raise LinkConfigError(f"{where}.age_ms is only for kind = late")
    return Fault(
        vehicle=vehicle,
        kind=str(kind),
        window=_window(item, where, open_end=True),
        age_ms=age,
    )
