"""Description of the machine and the code version that ran an experiment.

Records what can change timing results (operating system, WSL, CPU model,
logical CPUs, CPUs the process may use, memory, Python, installed package
versions) and the git commit of the code. It records no user name, host
name, serial number or network address.
"""

from __future__ import annotations

import os
import platform
import re
import subprocess
import sys
from importlib import metadata
from pathlib import Path
from typing import Any


def _read(path: str) -> str | None:
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _cpu_model() -> str:
    cpuinfo = _read("/proc/cpuinfo")
    if cpuinfo:
        for line in cpuinfo.splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    if sys.platform == "darwin":
        try:
            out = subprocess.run(
                ["sysctl", "-n", "machdep.cpu.brand_string"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
            if out.stdout.strip():
                return out.stdout.strip()
        except (OSError, subprocess.SubprocessError):
            pass
    return platform.processor() or "unknown"


def _memory_total_mib() -> float | None:
    meminfo = _read("/proc/meminfo")
    if meminfo:
        for line in meminfo.splitlines():
            if line.startswith("MemTotal:"):
                return round(int(line.split()[1]) / 1024.0, 1)
    return None


def _usable_cpus() -> int | None:
    getter = getattr(os, "sched_getaffinity", None)
    if getter is None:
        return None
    try:
        return len(getter(0))
    except OSError:
        return None


def is_wsl() -> bool:
    """Tell whether this process runs inside WSL."""
    version = _read("/proc/version") or ""
    return "microsoft" in (platform.release() + version).lower()


def describe_machine() -> dict[str, Any]:
    """Return a JSON-ready description of this machine."""
    return {
        "system": platform.system(),
        "release": platform.release(),
        "platform": platform.platform(),
        "architecture": platform.machine(),
        "wsl": is_wsl(),
        "cpu_model": _cpu_model(),
        "logical_cpus": os.cpu_count(),
        "usable_cpus": _usable_cpus(),
        "memory_total_mib": _memory_total_mib(),
        "python": platform.python_version(),
        "python_implementation": platform.python_implementation(),
    }


def normalize_name(name: str) -> str:
    """Return a distribution name in its normalized form (PEP 503)."""
    return re.sub(r"[-_.]+", "-", name).lower()


def installed_packages() -> dict[str, str]:
    """Return the version of each installed distribution, by name.

    Names are normalized (PEP 503) and sorted, so the manifests of two runs
    compare line by line. When a name is installed twice, the copy that
    comes first on the import path wins, as it does for ``import``.
    """
    packages: dict[str, str] = {}
    for dist in metadata.distributions():
        name = dist.name
        if not name:  # broken metadata
            continue
        packages.setdefault(normalize_name(name), dist.version)
    return dict(sorted(packages.items()))


# Folder of run outputs, from the top of the repository. Its files are
# not code, and the outputs of earlier parts of a run are still uncommitted
# when later parts start, so the dirty check leaves it out.
RESULTS_DIR = "results"


def git_state(root: str | Path | None = None) -> dict[str, Any]:
    """Commit and working-tree state of the repository at ``root``.

    ``dirty`` is true when a file outside ``results/`` differs from the
    commit or is not tracked (ignored files do not count). Returns
    ``{"commit": None}`` when git or the repository is absent.
    """
    cwd = Path(root) if root is not None else Path.cwd()

    def git(*args: str) -> str | None:
        try:
            out = subprocess.run(
                ["git", *args],
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        return out.stdout.strip() if out.returncode == 0 else None

    commit = git("rev-parse", "HEAD")
    if commit is None:
        return {"commit": None}
    status = (
        git(
            "status",
            "--porcelain",
            "--",
            ":(top)",
            f":(top,exclude){RESULTS_DIR}",
        )
        or ""
    )
    return {
        "commit": commit,
        "branch": git("rev-parse", "--abbrev-ref", "HEAD"),
        "dirty": bool(status.strip()),
    }
