"""Start and stop of the simulators, with small programs in their place."""

from __future__ import annotations

import socket
import sys
import time
from pathlib import Path

import pytest

from mission_dt.sitl.simulators import (
    PARAMETERS,
    Simulators,
    SimVehicle,
    binaries_folder,
    command,
)

BOAT = SimVehicle("b", "surface", 3, -30.05, -51.17, 90.0)
QUAD = SimVehicle("q", "aerial", 4, -30.05, -51.17, 0.0, {"SIM_WIND_SPD": 8})


def test_command_and_address() -> None:
    line = command(QUAD, Path("bin"), [Path("a.parm"), Path("b.parm")])
    assert Path(line[0]) == Path("bin/arducopter")
    assert line[line.index("--home") + 1] == "-30.0500000,-51.1700000,0,0.0"
    assert line[line.index("--defaults") + 1] == "a.parm,b.parm"
    assert QUAD.url == "tcp:127.0.0.1:5800"
    assert command(BOAT, Path("bin"), [])[0].endswith("ardurover")


def test_parameter_files_exist() -> None:
    for path in PARAMETERS.values():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#"):
                name, value = line.split()
                assert name.isupper()
                float(value)


def test_folder_of_the_simulators(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MDT_ARDUPILOT", "elsewhere")
    assert binaries_folder() == Path("elsewhere")
    monkeypatch.delenv("MDT_ARDUPILOT")
    assert binaries_folder().parts[-2:] == ("ardupilot-4.7.1", "bin")


def programs(folder: Path, body: str) -> Path:
    folder.mkdir()
    for name in ("ardurover", "arducopter"):
        path = folder / name
        path.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
        path.chmod(0o755)
    return folder


@pytest.mark.skipif(sys.platform == "win32", reason="needs a shell")
def test_start_and_stop(tmp_path: Path) -> None:
    folder = programs(tmp_path / "bin", 'echo "$@"; exec sleep 60')
    with Simulators([BOAT, QUAD], tmp_path / "run", folder) as simulators:
        assert set(simulators.pids) == {"b", "q"}
        assert simulators.dead() == []
        began = time.monotonic()
    assert time.monotonic() - began < 5
    assert simulators.dead() == ["b", "q"]
    extra = tmp_path / "run" / "q" / "extra.parm"
    assert extra.read_text(encoding="utf-8") == "SIM_WIND_SPD 8\n"
    assert not (tmp_path / "run" / "b" / "extra.parm").exists()


@pytest.mark.skipif(sys.platform == "win32", reason="needs a shell")
def test_missing_program_stops_the_others(tmp_path: Path) -> None:
    folder = programs(tmp_path / "bin", "exec sleep 60")
    (folder / "arducopter").unlink()
    simulators = Simulators([BOAT, QUAD], tmp_path / "run", folder)
    with pytest.raises(FileNotFoundError):
        simulators.__enter__()
    assert simulators.dead() == ["b"]


def test_a_port_in_use_stops_the_flight(tmp_path: Path) -> None:
    with socket.socket() as other:
        other.bind(("127.0.0.1", BOAT.port))
        other.listen()
        simulators = Simulators([BOAT], tmp_path / "run", tmp_path)
        with pytest.raises(RuntimeError, match="in use"):
            simulators.__enter__()


@pytest.mark.skipif(sys.platform == "win32", reason="needs a shell")
def test_folder_may_be_relative(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    folder = programs(tmp_path / "bin", 'echo "$@"; exec sleep 60')
    monkeypatch.chdir(tmp_path)
    with Simulators([QUAD], Path("flight"), folder):
        extra = tmp_path / "flight" / "q" / "extra.parm"
        log = tmp_path / "flight" / "q" / "simulator.log"
        end = time.monotonic() + 10
        while not log.read_text(encoding="utf-8"):
            assert time.monotonic() < end
            time.sleep(0.05)
        assert str(extra) in log.read_text(encoding="utf-8")
        assert extra.read_text(encoding="utf-8") == "SIM_WIND_SPD 8\n"
