"""Link emulation and vehicle faults (mission_dt.link, ADR 0006)."""

from __future__ import annotations

import math
import random
import threading
import time
from pathlib import Path
from typing import Any

import pytest

from mission_dt.bench.traces import (
    GilbertElliott,
    bernoulli_mask,
    gilbert_elliott_mask,
)
from mission_dt.link import (
    CAUSE_LOSS,
    CAUSE_OUTAGE,
    CAUSE_PARTITION,
    CAUSE_SILENT,
    CAUSE_TRACE_END,
    DELIVERED,
    DOWN,
    RECORD_COLUMNS,
    UP,
    DelayLine,
    Fault,
    Link,
    LinkConfig,
    LinkConfigError,
    LinkProfile,
    TraceRow,
    VehicleLink,
    Window,
    link_seed,
    load_trace,
    parse_link_config,
    records_csv,
)


class FakeClock:
    """A clock the test moves by hand."""

    def __init__(self, t: float = 1000.0) -> None:
        self.t = t

    def __call__(self) -> float:
        return self.t


# ---------------------------------------------------------------- seeds


def test_link_seed_is_stable_and_distinct() -> None:
    a = link_seed(1, "v0", UP, "loss")
    assert a == link_seed(1, "v0", UP, "loss")
    others = {
        link_seed(2, "v0", UP, "loss"),
        link_seed(1, "v1", UP, "loss"),
        link_seed(1, "v0", DOWN, "loss"),
        link_seed(1, "v0", UP, "delay"),
    }
    assert a not in others
    assert len(others) == 4
    assert link_seed(None, "v0", UP, "loss") is None


# ---------------------------------------------------------------- fates


def bernoulli(p: float, **kw: Any) -> LinkProfile:
    return LinkProfile(loss="bernoulli", p=p, **kw)


def test_same_seed_same_fates_and_query_order_does_not_matter() -> None:
    prof = bernoulli(0.3, delay_ms=20.0, jitter_ms=10.0)
    a = Link("v0", UP, prof, seed=7)
    b = Link("v0", UP, prof, seed=7)
    forward = [a.base_fate(i) for i in range(1, 51)]
    backward = [b.base_fate(i) for i in range(50, 0, -1)][::-1]
    assert forward == backward
    assert a.base_fate(10) == forward[9]  # asked twice: same answer


def test_directions_and_vehicles_draw_independently() -> None:
    prof = bernoulli(0.5)
    fates = [
        [Link(v, d, prof, seed=3).base_fate(i)[0] for i in range(1, 65)]
        for v, d in (("v0", UP), ("v0", DOWN), ("v1", UP))
    ]
    assert fates[0] != fates[1]
    assert fates[0] != fates[2]


def test_losses_do_not_depend_on_the_delay_settings() -> None:
    plain = Link("v0", UP, bernoulli(0.4), seed=5)
    delayed = Link(
        "v0", UP, bernoulli(0.4, delay_ms=50.0, jitter_ms=30.0), seed=5
    )
    assert [plain.base_fate(i)[0] for i in range(1, 200)] == [
        delayed.base_fate(i)[0] for i in range(1, 200)
    ]


def test_loss_models_match_the_trace_models_of_p0() -> None:
    seed = 11
    loss_seed = link_seed(seed, "v0", UP, "loss")
    b = Link("v0", UP, bernoulli(0.25), seed=seed)
    assert [b.base_fate(i)[0] for i in range(1, 301)] == bernoulli_mask(
        300, 0.25, random.Random(loss_seed)
    )
    ge = GilbertElliott(p_gb=0.1, p_bg=0.3, loss_good=0.05, loss_bad=0.9)
    g = Link("v0", UP, LinkProfile(loss="gilbert_elliott", ge=ge), seed)
    assert [g.base_fate(i)[0] for i in range(1, 301)] == (
        gilbert_elliott_mask(300, ge, random.Random(loss_seed))
    )


def test_delay_is_uniform_around_the_base_and_never_negative() -> None:
    link = Link("v0", UP, LinkProfile(delay_ms=5.0, jitter_ms=10.0), seed=1)
    delays = [link.base_fate(i)[1] for i in range(1, 2001)]
    assert all(0.0 <= d <= 15.0 for d in delays)
    assert min(delays) == 0.0  # values below zero are cut
    assert max(delays) > 14.0


def test_windows_decide_before_the_loss_model() -> None:
    prof = bernoulli(0.0, outages=(Window(1.0, 2.0),))
    link = Link("v0", UP, prof, seed=1, partitions=[Window(3.0, 4.0)])
    assert link.fate(1, 0.5).cause == DELIVERED
    assert link.fate(2, 1.0).cause == CAUSE_OUTAGE
    assert link.fate(3, 1.99).cause == CAUSE_OUTAGE
    assert link.fate(4, 2.0).cause == DELIVERED
    assert link.fate(5, 3.5).cause == CAUSE_PARTITION
    assert link.fate(6, 3.5, silenced=True).cause == CAUSE_SILENT


def test_a_window_keeps_the_losses_of_the_other_messages() -> None:
    plain = Link("v0", UP, bernoulli(0.3), seed=9)
    with_outage = Link(
        "v0", UP, bernoulli(0.3, outages=(Window(0.0, 1.0),)), seed=9
    )
    for i in range(1, 100):
        t = 0.5 if i < 10 else 2.0  # the first nine fall in the outage
        expected = plain.fate(i, t)
        got = with_outage.fate(i, t)
        if i < 10:
            assert got.cause == CAUSE_OUTAGE
        else:
            assert got == expected


def test_a_late_fault_adds_its_age() -> None:
    link = Link("v0", UP, LinkProfile(delay_ms=10.0), seed=1)
    fate = link.fate(1, 0.0, extra_delay_ms=300.0)
    assert fate.delivered
    assert fate.delay_ms == pytest.approx(310.0)


def test_a_trace_gives_the_fates_and_runs_out_as_an_error() -> None:
    rows = (TraceRow(True, 5.0), TraceRow(False, 0.0), TraceRow(True, 0.0))
    link = Link("v0", UP, LinkProfile(loss="trace", trace=rows), seed=None)
    assert link.fate(1, 0.0).delay_ms == pytest.approx(5.0)
    assert link.fate(2, 0.0).cause == CAUSE_LOSS
    assert link.fate(3, 0.0).cause == DELIVERED
    assert link.fate(4, 0.0).cause == CAUSE_TRACE_END
    assert link.errors == 1


def test_message_indices_start_at_one() -> None:
    with pytest.raises(ValueError, match=">= 1"):
        Link("v0", UP, LinkProfile(), seed=1).base_fate(0)


# ---------------------------------------------------------------- delay line


def test_delay_line_hands_over_in_due_order_and_drains_on_close() -> None:
    line = DelayLine()
    out: list[int] = []
    lock = threading.Lock()

    def put(x: int) -> None:
        with lock:
            out.append(x)

    now = time.monotonic()
    for x, dt in ((3, 0.06), (1, 0.02), (2, 0.04)):
        assert line.submit(now + dt, lambda x=x: put(x))
    assert line.close(timeout_s=5.0)
    assert out == [1, 2, 3]
    assert line.handed_over == 3
    assert not line.submit(now, lambda: put(9))  # closed
    assert out == [1, 2, 3]


def test_delay_line_counts_failing_callables_and_goes_on() -> None:
    line = DelayLine()
    out: list[str] = []

    def boom() -> None:
        raise RuntimeError("boom")

    now = time.monotonic()
    line.submit(now, boom)
    line.submit(now + 0.01, lambda: out.append("after"))
    assert line.close(timeout_s=5.0)
    assert out == ["after"]
    assert len(line.errors) == 1
    assert "boom" in line.errors[0]


# ---------------------------------------------------------------- vehicle


def vehicle(
    up: LinkProfile | None = None,
    down: LinkProfile | None = None,
    faults: tuple[Fault, ...] = (),
    clock: FakeClock | None = None,
) -> VehicleLink:
    clock = clock or FakeClock()
    return VehicleLink(
        "v0",
        Link("v0", UP, up or LinkProfile(), seed=1),
        Link("v0", DOWN, down or LinkProfile(), seed=1),
        faults,
        clock,
    )


def test_zero_delay_hands_over_in_the_calling_thread() -> None:
    vl = vehicle(up=bernoulli(0.0))
    vl.start()
    caller = threading.current_thread()
    seen: list[threading.Thread] = []
    assert vl.send_up(1, lambda: seen.append(threading.current_thread()))
    assert seen == [caller]
    assert vl.close()
    (row,) = vl.rows()
    assert row[6] == DELIVERED
    assert row[9] != ""


def test_no_thread_without_delays() -> None:
    vl = vehicle(up=bernoulli(0.5))
    vl.start()
    assert not vl.delivery_thread
    assert vl.close()
    delayed = vehicle(up=LinkProfile(delay_ms=1.0))
    delayed.start()
    assert delayed.delivery_thread
    assert delayed.close()


def test_delayed_messages_arrive_later_from_one_thread() -> None:
    vl = vehicle(up=LinkProfile(delay_ms=30.0), clock=FakeClock())
    vl.start()
    got: list[float] = []
    t_sent = time.monotonic()
    assert vl.send_up(1, lambda: got.append(time.monotonic()))
    assert got == []
    assert vl.close()
    assert got
    assert got[0] - t_sent >= 0.025


def test_silent_and_late_faults_and_the_frozen_window() -> None:
    clock = FakeClock(100.0)
    faults = (
        Fault(0, "silent", Window(2.0, 3.0)),
        Fault(0, "late", Window(4.0), age_ms=250.0),
        Fault(0, "frozen", Window(5.0, 6.0)),
    )
    vl = vehicle(faults=faults, clock=clock)
    vl.start(100.0)
    out: list[int] = []
    clock.t = 102.5
    assert not vl.send_up(1, lambda: out.append(1))
    assert vl.plan_up(1, 2.5)[1] == "silent"
    clock.t = 105.5
    assert vl.plan_up(3, 5.5)[1] == "late"
    assert vl.send_up(2, lambda: out.append(2))  # late: on its way
    assert vl.close()
    assert out == [2]
    rows = vl.rows()
    assert (rows[0][6], rows[0][7]) == (CAUSE_SILENT, "silent")
    assert rows[1][7] == "late"
    assert rows[1][8] == pytest.approx(250.0)


def test_nothing_passes_after_close() -> None:
    vl = vehicle()
    vl.start()
    assert vl.close()
    assert not vl.send_up(1, lambda: None)
    assert not vl.receive_down(1, lambda: None)
    assert vl.rows() == []


def test_commands_pass_the_down_link_with_their_own_fates() -> None:
    vl = vehicle(down=bernoulli(1.0))
    vl.start()
    assert not vl.receive_down(1, lambda: None)
    assert vl.close()
    (row,) = vl.rows()
    assert (row[1], row[6]) == (DOWN, CAUSE_LOSS)


def test_records_csv_has_the_documented_columns() -> None:
    vl = vehicle(up=bernoulli(0.0))
    vl.start()
    vl.send_up(1, lambda: None)
    vl.close()
    text = records_csv(vl.rows())
    lines = text.splitlines()
    assert lines[0] == ",".join(RECORD_COLUMNS)
    assert lines[1].startswith("v0,up,1,")


# ---------------------------------------------------------------- config


def test_no_configuration_leaves_every_vehicle_untouched() -> None:
    config = parse_link_config({"n_agents": 3})
    assert not config.active
    assert config.for_vehicle(0, "v0", seed=1) is None


def test_partitions_and_faults_reach_only_their_vehicles() -> None:
    config = parse_link_config(
        {
            "n_agents": 3,
            "link": {
                "partitions": [{"vehicles": [1], "start_s": 1.0, "end_s": 2.0}]
            },
            "faults": [{"vehicle": 2, "kind": "silent", "start_s": 0.0}],
        }
    )
    assert config.for_vehicle(0, "v0", 1) is None
    one = config.for_vehicle(1, "v1", 1)
    two = config.for_vehicle(2, "v2", 1)
    assert one is not None
    assert one.up.partitions == (Window(1.0, 2.0),)
    assert one.down.partitions == (Window(1.0, 2.0),)
    assert two is not None
    assert two.faults[0].window.end_s == math.inf


def test_dotted_keys_override_the_table() -> None:
    config = parse_link_config(
        {
            "link": {"up": {"loss": "bernoulli", "p": 0.1}},
            "link.up.p": 0.3,
            "link.down.delay_ms": 15,
        }
    )
    assert config.up.p == pytest.approx(0.3)
    assert config.down.delay_ms == pytest.approx(15.0)


def test_parse_gilbert_elliott_defaults() -> None:
    config = parse_link_config(
        {
            "link": {
                "down": {"loss": "gilbert_elliott", "p_gb": 0.1, "p_bg": 0.5}
            }
        }
    )
    assert config.down.ge == GilbertElliott(0.1, 0.5, 0.0, 1.0)


@pytest.mark.parametrize(
    ("params", "message"),
    [
        ({"link": {"sideways": {}}}, "unknown keys in link"),
        ({"link": {"up": {"loss": "magic"}}}, "loss must be one of"),
        ({"link": {"up": {"loss": "bernoulli"}}}, "needs p"),
        ({"link": {"up": {"loss": "bernoulli", "p": 1.5}}}, "probability"),
        ({"link": {"up": {"p": 0.1}}}, "only for loss = bernoulli"),
        (
            {"link": {"up": {"loss": "bernoulli", "p": 0.1, "p_gb": 0.1}}},
            "only for loss = gilbert_elliott",
        ),
        ({"link": {"up": {"loss": "gilbert_elliott", "p_gb": 0.1}}}, "p_bg"),
        (
            {
                "link": {
                    "up": {"loss": "gilbert_elliott", "p_gb": 0.0, "p_bg": 0.0}
                }
            },
            "both be zero",
        ),
        ({"link": {"up": {"delay_ms": -1}}}, ">= 0"),
        ({"link": {"up": {"delay_ms": True}}}, "must be a number"),
        ({"link": {"up": {"jitter_ms": "5"}}}, "must be a number"),
        ({"link": {"up": {"delay": 5}}}, "unknown keys"),
        ({"link": {"up": {"outages": [{"start_s": 2.0}]}}}, "needs end_s"),
        (
            {"link": {"up": {"outages": [{"start_s": 2.0, "end_s": 1.0}]}}},
            "after start_s",
        ),
        ({"link": {"up": {"loss": "trace"}}}, "needs trace"),
        ({"link.sideways.p": 0.1}, "dotted link key"),
        ({"link.up": 0.1}, "dotted link key"),
        (
            {"n_agents": 2, "link": {"partitions": [{"vehicles": [2]}]}},
            "does not exist",
        ),
        (
            {"link": {"partitions": [{"vehicles": [], "start_s": 0}]}},
            "non-empty list",
        ),
        (
            {
                "link": {
                    "partitions": [
                        {
                            "vehicles": [0],
                            "start_s": 0,
                            "end_s": 1,
                            "directions": ["left"],
                        }
                    ]
                }
            },
            "directions",
        ),
        ({"faults": [{"kind": "silent", "start_s": 0}]}, "needs vehicle"),
        (
            {"faults": [{"vehicle": 0, "kind": "lying", "start_s": 0}]},
            "kind must be one of",
        ),
        (
            {"faults": [{"vehicle": 0, "kind": "late", "start_s": 0}]},
            "needs age_ms",
        ),
        (
            {
                "faults": [
                    {"vehicle": 0, "kind": "silent", "start_s": 0, "age_ms": 5}
                ]
            },
            "only for kind = late",
        ),
        ({"faults": {"vehicle": 0}}, "list of tables"),
    ],
)
def test_invalid_configurations_are_rejected(
    params: dict[str, Any], message: str
) -> None:
    with pytest.raises(LinkConfigError, match=message):
        parse_link_config(params)


# ---------------------------------------------------------------- traces


def test_load_trace_and_use_it(tmp_path: Path) -> None:
    path = tmp_path / "trace.csv"
    path.write_text("delivered,delay_ms\n1,12.5\n0,0\n", encoding="utf-8")
    assert load_trace(path) == (TraceRow(True, 12.5), TraceRow(False, 0.0))
    config = parse_link_config(
        {"link": {"up": {"loss": "trace", "trace": str(path)}}}
    )
    assert config.up.trace_file == str(path)
    assert config.up.max_delay_ms == pytest.approx(12.5)


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("delivered\n1\n", "columns"),
        ("delivered,delay_ms\n2,0\n", "delivered 0/1"),
        ("delivered,delay_ms\n1,x\n", "must be a number"),
        ("delivered,delay_ms\n1,-3\n", ">= 0"),
        ("delivered,delay_ms\n", "no rows"),
    ],
)
def test_invalid_traces_are_rejected(
    tmp_path: Path, text: str, message: str
) -> None:
    path = tmp_path / "trace.csv"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(LinkConfigError, match=message):
        load_trace(path)


def test_missing_trace_file(tmp_path: Path) -> None:
    with pytest.raises(LinkConfigError, match="cannot read trace"):
        load_trace(tmp_path / "none.csv")


def test_a_trace_excludes_delay_settings(tmp_path: Path) -> None:
    path = tmp_path / "trace.csv"
    path.write_text("delivered,delay_ms\n1,0\n", encoding="utf-8")
    with pytest.raises(LinkConfigError, match="own delays"):
        parse_link_config(
            {
                "link": {
                    "up": {"loss": "trace", "trace": str(path), "delay_ms": 5}
                }
            }
        )


def test_link_config_defaults_are_inactive() -> None:
    assert not LinkConfig().active
    assert not LinkProfile().active
    assert not LinkProfile().delays


def body(seq: int, t: float) -> dict:
    return {"seq": seq, "t_pub": t, "t_meas": t - 0.001, "gps": [seq, 0, 0]}


@pytest.mark.parametrize(
    ("kind", "measured"), [("frozen", [1.999] * 2), ("stuck", [1.999, 2.999])]
)
def test_repeated_states_differ_in_the_measurement_time(
    kind: str, measured: list[float]
) -> None:
    """A repeated sample keeps its time; a stuck sensor does not (D59)."""
    vl = vehicle(faults=(Fault(0, kind, Window(2.0, 4.0)),))
    vl.start(0.0)
    before = vl.reported(body(1, 1.0))
    held = [vl.reported(body(2, 2.0)), vl.reported(body(3, 3.0))]
    after = vl.reported(body(4, 4.0))
    assert before == body(1, 1.0)
    assert after == body(4, 4.0)
    assert [b["gps"][0] for b in held] == [2, 2]
    assert [(b["seq"], b["t_pub"]) for b in held] == [(2, 2.0), (3, 3.0)]
    assert [b["t_meas"] for b in held] == pytest.approx(measured)
    assert vl.plan_up(2, 2.0)[1] == kind


def test_the_sending_time_can_be_given() -> None:
    vl = vehicle(clock=FakeClock(100.0))
    vl.start(100.0)
    assert vl.send_up(1, lambda: None, now=101.5)
    assert vl.rows()[0][3:5] == [101.5, 1.5]
