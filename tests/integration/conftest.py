"""Broker for the integration tests.

The tests need an MQTT broker on 127.0.0.1:1883, as the experiments. If
none is running and the ``mosquitto`` program exists, the fixture starts
one with the repository's ``mosquitto.conf`` and stops it at the end.
Without a broker the tests are skipped, unless the environment variable
MDT_REQUIRE_BROKER=1 is set (as in CI), in which case they fail.
"""

from __future__ import annotations

import os
import shutil
import socket
import subprocess
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HOST, PORT = "127.0.0.1", 1883


def broker_up(timeout: float = 0.5) -> bool:
    """Tell whether something accepts TCP connections on the MQTT port."""
    try:
        with socket.create_connection((HOST, PORT), timeout=timeout):
            return True
    except OSError:
        return False


@pytest.fixture(scope="session")
def broker() -> Iterator[None]:
    """Make sure a broker runs on 127.0.0.1:1883 during the session."""
    process = None
    if not broker_up():
        exe = shutil.which("mosquitto")
        if exe:
            process = subprocess.Popen(
                [exe, "-c", str(ROOT / "mosquitto.conf")],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            for _ in range(50):
                if broker_up():
                    break
                time.sleep(0.1)
    if not broker_up():
        message = "no MQTT broker on 127.0.0.1:1883 (install Mosquitto)"
        if os.environ.get("MDT_REQUIRE_BROKER") == "1":
            pytest.fail(message)
        pytest.skip(message)
    yield
    if process is not None:
        process.terminate()
        process.wait(timeout=10)
