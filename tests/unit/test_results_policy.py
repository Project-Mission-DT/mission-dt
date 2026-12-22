"""Results of papers not yet accepted stay out of the repository (ADR 0007).

``.gitignore`` lists the public results; every other file under
``results/`` is ignored, and neither the commit hook nor these tests
accept one that was staged by force.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / "scripts" / "hooks" / "pre-commit"
PRIVATE = "results/sessions/20990101-0000/s01/session.json"
PUBLIC = "results/sessions/20261220-2245/s01/session.json"

pytestmark = [
    pytest.mark.unit,
    pytest.mark.skipif(shutil.which("git") is None, reason="needs git"),
]


def git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    # A commit hook that runs the tests sets GIT_DIR and GIT_INDEX_FILE;
    # the scratch repositories must not inherit them.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.org", *args],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q")
    shutil.copy(ROOT / ".gitignore", tmp_path / ".gitignore")
    for name in (PRIVATE, PUBLIC, "results/X1/run/report.json"):
        path = tmp_path / name
        path.parent.mkdir(parents=True)
        path.write_text("{}", encoding="utf-8")
    return tmp_path


def install_hook(repo: Path) -> None:
    hook = repo / ".git" / "hooks" / "pre-commit"
    hook.parent.mkdir(exist_ok=True)
    hook.write_bytes(HOOK.read_bytes().replace(b"\r\n", b"\n"))
    hook.chmod(0o755)


def test_no_unpublished_result_is_tracked() -> None:
    # The environment is kept: inside a commit hook, GIT_INDEX_FILE names
    # the files that are about to be committed.
    out = subprocess.run(
        ["git", "ls-files", "-c", "-i", "--exclude-standard", "--", "results"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if out.returncode != 0:  # source archive without .git
        pytest.skip("not a git repository")
    assert out.stdout.splitlines() == []


def test_add_all_takes_only_public_results(repo: Path) -> None:
    assert git(repo, "add", "-A").returncode == 0
    staged = git(repo, "ls-files", "--", "results").stdout.splitlines()
    assert staged == [PUBLIC]


def test_hook_refuses_results_staged_by_force(repo: Path) -> None:
    install_hook(repo)
    git(repo, "add", "-f", PRIVATE)
    out = git(repo, "commit", "-m", "x")
    assert out.returncode != 0
    assert PRIVATE in out.stderr


def test_hook_accepts_public_results(repo: Path) -> None:
    install_hook(repo)
    git(repo, "add", "-A")
    out = git(repo, "commit", "-m", "x")
    assert out.returncode == 0, out.stderr
