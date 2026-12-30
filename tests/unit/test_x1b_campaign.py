"""The campaign of X1b, with flights that are fake."""

from __future__ import annotations

import zipfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fcntl", reason="the campaign runs on Linux")
pytest.importorskip("pymavlink")

from experiments.x1 import campaign as cp
from experiments.x1.rounds import Job, Outcome
from experiments.x1b import campaign as cb
from experiments.x1b.plan import REHEARSAL

SEED = "0" * 32
OBSERVED = {
    "level_rate_mps": 9.0,
    "vertical_rate_mps": 1.8,
    "acceleration_mps2": 3.0,
    "position_error_m": 0.2,
    "altitude_error_m": 0.2,
    "velocity_error_mps": 0.1,
}


def good(error_m: float = 1.0) -> dict[str, Any]:
    vehicle = {
        "real_time_factor": 1.0,
        "largest_gap_ms": 40.0,
        "observed": OBSERVED,
        "over_limits": [],
        "track_error_m": {"p50": 0.2, "p95": 0.6, "max": error_m},
    }
    stretch = {
        "vehicles": ["g1-quad1"],
        "start_s": 10.0,
        "end_s": 12.5,
        "known_s": 10.0,
        "depth": 4.0,
    }
    return {
        "vehicles": {"g1-boat1": dict(vehicle), "g1-quad1": dict(vehicle)},
        "frame_p99_ms": 6.0,
        "overruns": 0,
        "verdicts": {"g1-zone": {"met": False, "when": [stretch]}},
        "alerts": [{"id": 1}],
    }


class FakeRounds:
    """Stands for ``fly_round`` and may stop, as in a power failure."""

    def __init__(self) -> None:
        self.rounds: list[list[str]] = []
        self.jobs: dict[str, Job] = {}
        self.stop_after: int | None = None

    def __call__(self, jobs: Sequence[Job], base: Path) -> list[Outcome]:
        for job in jobs:
            (base / job.name).mkdir(parents=True)
            (base / job.name / "mission.mcap").write_bytes(job.name.encode())
        if self.stop_after == len(self.rounds):
            self.stop_after = None
            raise KeyboardInterrupt
        self.rounds.append([job.name for job in jobs])
        self.jobs.update({job.name: job for job in jobs})
        return [
            Outcome(j.name, good(40.0 if j.name[0] == "l" else 1.0))
            for j in jobs
        ]


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    memory = tmp_path / "memory"
    memory.mkdir()
    monkeypatch.setattr(cb, "MEMORY", memory)
    monkeypatch.setattr(cb, "FREE_MEMORY_GIB", 0.0)
    monkeypatch.setattr(cp, "FREE_GIB", 0.0)
    path = tmp_path / "disk" / "mission-dt-x1b-rehearsal"
    cb.CampaignB.create(path, SEED, REHEARSAL, cb.REHEARSED)
    return path


def test_campaign_goes_on_after_a_power_failure(folder: Path) -> None:
    fly = FakeRounds()
    assert cb.CampaignB(folder, fly).run_session() == cp.SESSION_DONE
    assert len(fly.rounds) == 1
    fly.stop_after = 1
    with pytest.raises(KeyboardInterrupt):
        cb.CampaignB(folder, fly).run_session()
    assert cb.CampaignB(folder, fly).air.exists()
    assert cb.CampaignB(folder, fly).run_session() == cp.ALL_DONE
    assert [len(r) for r in fly.rounds] == [5, 5]
    assert not cb.CampaignB(folder, fly).air.exists()
    records = sorted(p.name for p in (folder / "records").iterdir())
    assert len(records) == 10
    assert all(name.endswith(".mcap") for name in records)
    text = (folder / "report.md").read_text(encoding="utf-8")
    assert "- Flights: 10 of 10" in text
    assert "- Alerts kept: 10" in text
    assert "| near the limit | infeasible as planned |" in text
    assert "| zone-flight | zone | 2 | 2 | 0 |" in text
    with zipfile.ZipFile(folder / "results.zip") as archive:
        names = archive.namelist()
    assert sum(n.startswith("results/") for n in names) == 10


def test_result_describes_the_whole_flight(folder: Path) -> None:
    fly = FakeRounds()
    campaign = cb.CampaignB(folder, fly)
    campaign.run_session()
    content = campaign.result("c-001i")
    assert content["flight"]["form"] == "irregular"
    about = content["about"]
    assert about["place"]["land"]["waves"]
    assert {tuple(z["forbids"]) for z in about["forbidden_areas"]} == {
        ("flight",),
        ("navigation",),
    }
    assert fly.jobs["c-001i"].mission is not None
    assert '"environment"' in (fly.jobs["c-001i"].about or "")


def test_damaged_copy_is_noticed(folder: Path, tmp_path: Path) -> None:
    source = tmp_path / "mission.mcap"
    source.write_bytes(b"record")
    with pytest.raises(OSError, match="is damaged"):
        cb.CampaignB(folder)._take(source, tmp_path / "copy.mcap", "0" * 64)


def test_changed_code_stops_the_campaign(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cp, "code_digest", lambda *a, **k: "another")
    with pytest.raises(cp.CampaignError, match="X1b changed"):
        cb.CampaignB(folder, FakeRounds()).run_session()


def test_commands_create_run_and_refuse(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Any
) -> None:
    target = tmp_path / "new"
    args = ["new", str(target), "--seed", SEED, "--rehearsal"]
    assert cb.main(args) == 0
    assert "10 flights in 2 sessions" in capsys.readouterr().out
    assert cb.main(args) == cp.NOT_READY
    assert cb.main(["run", str(tmp_path / "missing")]) == cp.NOT_READY
    assert "no campaign" in capsys.readouterr().err
