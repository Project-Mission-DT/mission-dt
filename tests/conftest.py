"""Shared pytest configuration: test groups and Hypothesis profiles.

Groups (markers): tests in ``tests/unit`` and the Paper 1 tests in
``tests/`` are ``unit``; ``tests/property`` is ``property``;
``tests/integration`` is ``integration`` (needs an MQTT broker).

Hypothesis profiles: ``dev`` (default) and ``ci`` (more examples), chosen
with the environment variable HYPOTHESIS_PROFILE.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from hypothesis import HealthCheck, settings

settings.register_profile(
    "dev",
    max_examples=100,
    deadline=None,
    suppress_health_check=[HealthCheck.too_slow],
)
settings.register_profile(
    "ci",
    max_examples=400,
    deadline=None,
    derandomize=True,
    suppress_health_check=[HealthCheck.too_slow],
)
settings.load_profile(os.environ.get("HYPOTHESIS_PROFILE", "dev"))

TESTS = Path(__file__).resolve().parent


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Mark each test with its group, from the folder it lives in."""
    for item in items:
        folder = Path(str(item.fspath)).resolve().parent
        if folder == TESTS / "integration":
            item.add_marker(pytest.mark.integration)
        elif folder == TESTS / "property":
            item.add_marker(pytest.mark.property)
        else:
            item.add_marker(pytest.mark.unit)
