"""Writing, reading and cutting the record of a mission (ADR 0009)."""

from __future__ import annotations

import time
import tomllib
from pathlib import Path
from typing import Any

import pytest

from mission_dt.link import parse_link_config
from mission_dt.mission import parse_mission
from mission_dt.record import RecordError, RecordHeader, TrueState
from mission_dt.record.__main__ import main
from mission_dt.record.format import split_topic, vehicle_topic
from mission_dt.record.reader import load_record
from mission_dt.record.received import received
from mission_dt.record.recorder import MissionRecorder

ROOT = Path(__file__).resolve().parents[2]
T0 = 1_700_000_000.0
VEHICLES = {
    "quad1": {"domain": "aerial", "kind": "virtual"},
    "boat1": {"domain": "surface", "kind": "virtual"},
}
HEADER = RecordHeader("river", "abc123", 7, VEHICLES)


def telemetry(seq: int) -> dict[str, Any]:
    t = T0 + 0.12 * seq
    return {
        "t_pub": t,
        "t_meas": t - 0.002,
        "seq": seq,
        "gps": [-30.05770012345678, -51.17, 10.0],
    }


def state(i: int) -> TrueState:
    return TrueState(
        T0 + 0.02 * i,
        -30.0,
        -51.0,
        10.0,
        0.1,
        1.0,
        2.0,
        0.0,
        {"battery": 18.5},
    )


def write(path: Path, n: int = 50, header: RecordHeader = HEADER) -> None:
    with MissionRecorder(path, header, "schema = 1\n") as recorder:
        recorder.start(T0)
        for vehicle in header.vehicles:
            for i in range(1, n + 1):
                recorder.telemetry(vehicle, telemetry(i))
                recorder.command(vehicle, {"t_pub": T0 + i, "seq": i})
            for i in range(6 * n):
                recorder.truth(vehicle, state(i))


def test_what_is_written_is_read_back_exactly(tmp_path: Path) -> None:
    path = tmp_path / "m.mcap"
    write(path)
    record = load_record(path)
    assert record.complete
    assert record.header == HEADER
    assert list(record.telemetry) == ["quad1", "boat1"]  # header order
    assert record.mission_text == "schema = 1\n"
    assert record.t0 == T0
    assert record.telemetry["boat1"] == [telemetry(i) for i in range(1, 51)]
    assert record.truth["quad1"] == [state(i) for i in range(300)]
    assert record.commands["quad1"][0] == {"t_pub": T0 + 1, "seq": 1}
    assert [e["name"] for e in record.events] == ["start", "end"]


def test_a_record_is_never_replaced(tmp_path: Path) -> None:
    path = tmp_path / "m.mcap"
    write(path, 2)
    with pytest.raises(FileExistsError):
        MissionRecorder(path, HEADER)


def test_a_cut_record_can_be_read_up_to_the_cut(tmp_path: Path) -> None:
    path = tmp_path / "m.mcap"
    write(path, 400)
    data = path.read_bytes()
    whole = load_record(path)
    cut = tmp_path / "cut.mcap"
    counts = []
    unreadable = 0
    for size in range(0, len(data), max(1, len(data) // 150)):
        cut.write_bytes(data[:size])
        try:
            record = load_record(cut)
        except RecordError:
            unreadable += 1  # cut before the header
            assert not counts
            continue
        assert not record.complete
        for vehicle in VEHICLES:
            part = record.telemetry[vehicle]
            assert part == whole.telemetry[vehicle][: len(part)]
        counts.append(sum(len(s) for s in record.truth.values()))
    assert unreadable < 5
    assert counts == sorted(counts)
    assert counts[len(counts) // 2] > 0


def test_a_changed_byte_is_noticed(tmp_path: Path) -> None:
    """A damaged file is refused, or at least not called complete."""
    path = tmp_path / "m.mcap"
    write(path, 400)
    data = path.read_bytes()
    damaged = tmp_path / "damaged.mcap"
    refused = 0
    # the last part of the file is an index, which the reader does not use
    for at in range(10, int(len(data) * 0.9), len(data) // 60):
        changed = bytearray(data)
        changed[at] ^= 0xFF
        damaged.write_bytes(changed)
        try:
            assert not load_record(damaged).complete, at
        except RecordError:
            refused += 1
    assert refused > 30


def test_a_running_record_is_already_on_disk(tmp_path: Path) -> None:
    path = tmp_path / "m.mcap"
    recorder = MissionRecorder(path, HEADER)
    recorder.start(T0)
    for i in range(3000):
        recorder.truth("quad1", state(i))
    for _ in range(50):
        if load_record(path).truth["quad1"]:
            break
        time.sleep(0.1)
    part = load_record(path)
    assert part.truth["quad1"]
    assert not part.complete
    recorder.close()
    recorder.close()  # twice does no harm
    assert len(load_record(path).truth["quad1"]) == 3000
    with pytest.raises(ValueError, match="closed"):
        recorder.truth("quad1", state(0))


def test_a_failed_write_is_told_at_the_end(tmp_path: Path) -> None:
    recorder = MissionRecorder(tmp_path / "m.mcap", HEADER)
    recorder.event("bad", T0, {"value": float("nan")})
    with pytest.raises(RuntimeError, match="incomplete"):
        recorder.close()


def test_a_vehicle_outside_the_header_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "m.mcap"
    with MissionRecorder(path, HEADER) as recorder:
        recorder.telemetry("other", telemetry(1))
    with pytest.raises(RecordError, match="other"):
        load_record(path)


def test_topics_and_headers_of_other_files() -> None:
    assert split_topic(vehicle_topic("a/b", "truth")) == ("a/b", "truth")
    for topic in ("imu", "vehicles/a/other", "vehicles/truth"):
        with pytest.raises(RecordError):
            split_topic(topic)
    text = HEADER.to_json()
    assert RecordHeader.from_json(text) == HEADER
    for bad in ("{", "[]", text.replace('"schema": 1', '"schema": 9')):
        with pytest.raises(RecordError):
            RecordHeader.from_json(bad)


def test_a_record_without_a_start_has_no_instant_zero(tmp_path: Path) -> None:
    path = tmp_path / "m.mcap"
    with MissionRecorder(path, HEADER) as recorder:
        recorder.telemetry("quad1", telemetry(1))
    with pytest.raises(RecordError, match="started"):
        _ = load_record(path).t0


def test_links_over_a_record(tmp_path: Path) -> None:
    path = tmp_path / "m.mcap"
    write(path)
    record = load_record(path)
    free = received(record, parse_link_config({}), 7)
    assert len(free) == 100
    assert all(m.t_arrival == m.t_sent for m in free)

    config = parse_link_config(
        {
            "link": {
                "up": {
                    "delay_ms": 300.0,
                    "outages": [{"start_s": 1.0, "end_s": 2.0}],
                }
            },
            "faults": [
                {"vehicle": 1, "kind": "frozen", "start_s": 3.0},
                {"vehicle": 0, "kind": "silent", "start_s": 5.0},
            ],
        }
    )
    got = received(record, config, 7)
    assert [m.t_arrival for m in got] == sorted(m.t_arrival for m in got)
    assert all(m.t_arrival - m.t_sent == pytest.approx(0.3) for m in got)
    assert not [m for m in got if 1.0 <= m.t_sent - T0 < 2.0]
    assert max(m.t_sent for m in got if m.vehicle == "quad1") < T0 + 5.0
    held = [m for m in got if m.vehicle == "boat1" and m.t_sent - T0 >= 3.0]
    assert len(held) > 10
    assert len({m.body["t_meas"] for m in held}) == 1
    assert record.telemetry["boat1"][-1] == telemetry(50)  # left as it was


def test_a_short_trace_is_an_error(tmp_path: Path) -> None:
    path = tmp_path / "m.mcap"
    write(path)
    trace = tmp_path / "trace.csv"
    trace.write_text("delivered,delay_ms\n1,0\n", encoding="utf-8")
    config = parse_link_config(
        {"link": {"up": {"loss": "trace", "trace": str(trace)}}}
    )
    with pytest.raises(RecordError, match="trace"):
        received(load_record(path), config, 7)


def test_command_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "m.mcap"
    write(path)
    assert main([str(path)]) == 0
    text = capsys.readouterr().out
    assert "complete" in text
    assert "telemetry 50" in text
    assert "largest gap 20 ms" in text
    path.write_bytes(path.read_bytes()[:3000])
    assert main([str(path)]) == 0
    assert "INTERRUPTED" in capsys.readouterr().out
    assert main([str(tmp_path / "missing.mcap")]) == 2
    assert "error" in capsys.readouterr().err


def test_judging_needs_the_mission_file_of_the_record(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "m.mcap"
    with MissionRecorder(path, HEADER) as recorder:
        recorder.start(T0)
    assert main([str(path), "--judge"]) == 2
    assert "no mission file" in capsys.readouterr().err
    text = (ROOT / "configs/missions/river-survey.toml").read_text("utf-8")
    other = tmp_path / "other.mcap"
    with MissionRecorder(other, HEADER, text) as recorder:
        recorder.start(T0)
    assert main([str(other), "--judge"]) == 2
    assert "not the one" in capsys.readouterr().err


def test_true_verdicts_as_text(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    text = (ROOT / "configs/missions/river-survey.toml").read_text("utf-8")
    digest = parse_mission(tomllib.loads(text)).digest
    names = ("boat1", "boat2", "quad1", "quad2")
    header = RecordHeader(
        "river-survey", digest, 1, {n: {"domain": "surface"} for n in names}
    )
    path = tmp_path / "m.mcap"
    with MissionRecorder(path, header, text) as recorder:
        recorder.start(T0)
        for i in range(50):
            recorder.truth("boat1", state(i))
            recorder.truth("boat2", state(i))
    assert main([str(path), "--judge"]) == 0
    out = capsys.readouterr().out
    assert "keep-apart: not settled, no true state of quad1" in out
    assert "boats-in-river: VIOLATED" in out
    assert "boat1: 0.000 to 0.980 s" in out
