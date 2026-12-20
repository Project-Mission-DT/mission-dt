from __future__ import annotations

import getpass
import json
import platform
import shutil
import subprocess
from importlib import metadata
from pathlib import Path

import pytest

from mission_dt.bench import machine

REPO = Path(__file__).resolve().parents[2]


def test_describe_machine_has_the_timing_relevant_fields() -> None:
    info = machine.describe_machine()
    for key in (
        "system",
        "platform",
        "architecture",
        "wsl",
        "cpu_model",
        "logical_cpus",
        "usable_cpus",
        "memory_total_mib",
        "python",
    ):
        assert key in info
    assert isinstance(info["wsl"], bool)
    json.dumps(info)


def test_describe_machine_holds_no_host_or_user_name() -> None:
    text = json.dumps(machine.describe_machine()).lower()
    host = platform.node().lower()
    if len(host) > 3:
        assert host not in text
    try:
        user = getpass.getuser().lower()
    except (KeyError, OSError):  # no user database in some containers
        user = ""
    if len(user) > 3:
        assert user not in text


@pytest.mark.parametrize(
    ("name", "normalized"),
    [
        ("paho-mqtt", "paho-mqtt"),
        ("Paho_MQTT", "paho-mqtt"),
        ("zope.interface", "zope-interface"),
        ("A__b--C", "a-b-c"),
    ],
)
def test_normalize_name(name: str, normalized: str) -> None:
    assert machine.normalize_name(name) == normalized


def test_installed_packages_lists_the_dependencies() -> None:
    packages = machine.installed_packages()
    assert list(packages) == sorted(packages)
    for name in ("paho-mqtt", "pytest", "mission-dt"):
        assert name in packages
    assert packages["paho-mqtt"] == metadata.version("paho-mqtt")
    assert all(name == machine.normalize_name(name) for name in packages)
    json.dumps(packages)


def test_git_state_outside_a_repository(tmp_path: Path) -> None:
    assert machine.git_state(tmp_path) == {"commit": None}


def test_git_state_inside_the_repository() -> None:
    state = machine.git_state(REPO)
    if state["commit"] is None:  # source archive without .git
        return
    assert len(state["commit"]) == 40
    assert isinstance(state["dirty"], bool)


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.com",
            "-c",
            "commit.gpgsign=false",
            *args,
        ],
        cwd=repo,
        check=True,
        capture_output=True,
    )


@pytest.mark.skipif(shutil.which("git") is None, reason="needs git")
def test_git_state_dirty_ignores_the_results_folder(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    (repo / "src").mkdir(parents=True)
    (repo / "src" / "code.py").write_text("x = 1\n", encoding="utf-8")
    (repo / ".gitignore").write_text("ignored/\n", encoding="utf-8")
    _git(repo, "init", "-q")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "first")
    assert machine.git_state(repo)["dirty"] is False

    # Outputs of an earlier part of a run, and ignored files, do not count.
    (repo / "results" / "X0-E1" / "run").mkdir(parents=True)
    (repo / "results" / "X0-E1" / "run" / "report.md").write_text(
        "r", encoding="utf-8"
    )
    (repo / "ignored").mkdir()
    (repo / "ignored" / "cache").write_text("c", encoding="utf-8")
    assert machine.git_state(repo)["dirty"] is False

    # The same holds when the run starts in a subfolder.
    assert machine.git_state(repo / "src")["dirty"] is False

    # An untracked file elsewhere counts.
    (repo / "src" / "new.py").write_text("y = 2\n", encoding="utf-8")
    assert machine.git_state(repo)["dirty"] is True
    assert machine.git_state(repo / "src")["dirty"] is True
    (repo / "src" / "new.py").unlink()

    # A change to a tracked file counts.
    (repo / "src" / "code.py").write_text("x = 2\n", encoding="utf-8")
    assert machine.git_state(repo)["dirty"] is True
