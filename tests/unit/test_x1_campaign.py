"""Sessions of X1, interruptions and copies, with flights that are fake."""

from __future__ import annotations

import json
import zipfile
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("fcntl", reason="the campaign runs on Linux")
pytest.importorskip("pymavlink")

from experiments.x1 import campaign as cp
from experiments.x1.plan import Size
from experiments.x1.rounds import Job, Outcome

SIZE = Size(calibration=6, planned=3, random=3, session=6, together=6)
SEED = "0123456789abcdef0123456789abcdef"
OBSERVED = {
    "level_rate_mps": 9.0,
    "vertical_rate_mps": 1.8,
    "acceleration_mps2": 3.0,
    "position_error_m": 0.2,
    "altitude_error_m": 0.2,
    "velocity_error_mps": 0.1,
}


def good() -> dict[str, Any]:
    """Give a result in which a quadcopter of g2 left the area."""
    vehicle = {
        "real_time_factor": 1.0,
        "largest_gap_ms": 40.0,
        "observed": OBSERVED,
        "over_limits": [],
    }
    stretch = {
        "vehicles": ["g2-quad1"],
        "start_s": 10.0,
        "end_s": 12.5,
        "known_s": 10.0,
        "depth": 4.0,
    }
    return {
        "vehicles": {"g1-boat1": dict(vehicle), "g2-quad1": dict(vehicle)},
        "frame_p99_ms": 6.0,
        "overruns": 0,
        "verdicts": {
            "g1-area": {"met": True, "when": []},
            "g2-area": {"met": False, "when": [stretch]},
            "g3-boat-path": {
                "met": None,
                "reason": "the record ends at 300 s",
                "when": [],
            },
        },
    }


class FakeRounds:
    """Stands for ``fly_round``; ``change`` may spoil a result."""

    def __init__(self) -> None:
        self.rounds: list[list[str]] = []
        self.change: Callable[[str, int], dict[str, Any] | str | None] = (
            lambda name, attempt: None
        )
        self.stop_after: int | None = None
        self._tries: dict[str, int] = {}

    def __call__(self, jobs: Sequence[Job], base: Path) -> list[Outcome]:
        for job in jobs:
            (base / job.name).mkdir(parents=True)
        if self.stop_after is not None and len(self.rounds) >= self.stop_after:
            raise KeyboardInterrupt  # the power fails in the air
        self.rounds.append([job.name for job in jobs])
        outcomes = []
        for job in jobs:
            (base / job.name / "mission.mcap").write_bytes(job.name.encode())
            attempt = self._tries[job.name] = self._tries.get(job.name, 0) + 1
            result = self.change(job.name, attempt) or good()
            if isinstance(result, str):
                outcomes.append(Outcome(job.name, None, result))
            else:
                outcomes.append(Outcome(job.name, result))
        return outcomes


@pytest.fixture
def rounds() -> FakeRounds:
    return FakeRounds()


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    path = tmp_path / "x1" / "test"
    cp.Campaign.create(path, SEED, SIZE, "test")
    return path


def statuses(folder: Path) -> list[tuple[str, int, str]]:
    return [
        (line["flight"], line["attempt"], line["status"])
        for line in cp.read_journal(folder / cp.JOURNAL)
    ]


def test_sessions_follow_each_other_until_the_end(
    folder: Path, rounds: FakeRounds, tmp_path: Path
) -> None:
    copies = tmp_path / "copies"
    copies.mkdir()
    assert cp.Campaign(folder, rounds).run_session(copies) == cp.SESSION_DONE
    assert cp.Campaign(folder, rounds).run_session(copies) == cp.ALL_DONE
    assert cp.Campaign(folder, rounds).run_session(copies) == cp.ALL_DONE
    assert [len(r) for r in rounds.rounds] == [6, 6]
    assert {s for *_, s in statuses(folder)} == {cp.OK}
    target = copies / "mission-dt-x1-test"
    assert len(list((target / "records").glob("*.mcap"))) == 12
    assert not list((folder / "records").iterdir())  # moved, not copied
    with zipfile.ZipFile(target / "results.zip") as archive:
        names = archive.namelist()
        assert "report.md" in names
        assert sum(n.startswith("results/") for n in names) == 12
    text = (folder / "report.md").read_text(encoding="utf-8")
    assert "| calibration | 6 | 6 |" in text
    assert "Objectives without a true verdict: 12" in text


def test_interrupted_session_goes_on_from_the_last_flight(
    folder: Path, rounds: FakeRounds
) -> None:
    about = json.loads((folder / cp.CAMPAIGN).read_text(encoding="utf-8"))
    about["size"]["together"] = 2
    (folder / cp.CAMPAIGN).write_text(json.dumps(about), encoding="utf-8")
    rounds.stop_after = 2
    with pytest.raises(KeyboardInterrupt):
        cp.Campaign(folder, rounds).run_session()
    assert len(statuses(folder)) == 4
    assert (folder / cp.AIR).exists()
    with (folder / cp.JOURNAL).open("a", encoding="utf-8") as file:
        file.write('{"flight": "c-0')  # a line cut by the power failure
    rounds.stop_after = None
    assert cp.Campaign(folder, rounds).run_session() == cp.SESSION_DONE
    flown = [name for name, *_ in statuses(folder)]
    assert flown == [f"c-{i:03d}" for i in range(1, 7)]
    assert not (folder / cp.AIR).exists()


def slow() -> dict[str, Any]:
    """Give a result in which the computer fell behind."""
    result = good()
    result["vehicles"]["g1-boat1"]["largest_gap_ms"] = 150.0
    return result


def test_slow_flight_is_flown_again_and_failed_one_too(
    folder: Path, rounds: FakeRounds
) -> None:
    def change(name: str, attempt: int) -> dict[str, Any] | str | None:
        if name == "c-002" and attempt == 1:
            return slow()
        if name == "c-003" and attempt < 3:
            return "the broker did not start"
        if name == "c-004":
            return "always the same error"
        return None

    rounds.change = change
    campaign = cp.Campaign(folder, rounds)
    assert campaign.run_session() == cp.SESSION_DONE
    ends = {name: (n, status) for name, n, status in statuses(folder)}
    assert ends["c-001"] == (1, cp.OK)
    assert ends["c-002"] == (2, cp.OK)
    assert ends["c-003"] == (3, cp.OK)
    assert ends["c-004"] == (3, cp.GIVEN_UP)
    assert [len(r) for r in rounds.rounds] == [6, 3, 2]
    assert campaign.together() == SIZE.together  # one bad round only
    lines = cp.read_journal(folder / cp.JOURNAL)
    assert lines[1]["timing"]["gap_max_ms"] == 150.0
    assert [x["round"] for x in lines] == [1] * 6 + [2] * 3 + [3] * 2


def test_two_slow_rounds_leave_fewer_missions_at_a_time(
    folder: Path, rounds: FakeRounds
) -> None:
    rounds.change = lambda name, attempt: slow() if attempt < 3 else None
    assert cp.Campaign(folder, rounds).run_session() == cp.SESSION_DONE
    assert [len(r) for r in rounds.rounds] == [6, 6, 4, 2]
    assert {status for *_, status in statuses(folder)} == {cp.AGAIN, cp.OK}
    rounds.change = lambda name, attempt: None
    assert cp.Campaign(folder, rounds).run_session() == cp.ALL_DONE
    assert [len(r) for r in rounds.rounds[4:]] == [4, 2]  # it stays low
    text = (folder / "report.md").read_text(encoding="utf-8")
    assert "| 6 | 2 | 12 | 12 | 150.0 | 150.0 |" in text
    assert "| 4 | 4 | 12 | 0 | 40.0 | 40.0 |" in text


def test_spoiled_rounds_ask_for_a_fresh_start(
    folder: Path, rounds: FakeRounds, tmp_path: Path
) -> None:
    rounds.change = lambda name, attempt: slow()
    with pytest.raises(cp.BadRoundsError, match="3 rounds in a row"):
        cp.Campaign(folder, rounds).run_session(tmp_path)
    archive = tmp_path / "mission-dt-x1-test" / "results.zip"
    with zipfile.ZipFile(archive) as content:
        assert cp.JOURNAL in content.namelist()
    rounds.change = lambda name, attempt: None
    assert cp.Campaign(folder, rounds).run_session() == cp.SESSION_DONE
    assert cp.GIVEN_UP not in {status for *_, status in statuses(folder)}


def test_calibration_past_a_limit_stops_before_the_evaluation(
    folder: Path, rounds: FakeRounds
) -> None:
    fast = good()
    fast["vehicles"]["g2-quad1"]["over_limits"] = ["level_rate_mps"]
    rounds.change = lambda name, attempt: fast if name == "c-005" else None
    assert cp.Campaign(folder, rounds).run_session() == cp.OUTSIDE_LIMITS
    assert cp.Campaign(folder, rounds).run_session() == cp.OUTSIDE_LIMITS
    assert len(rounds.rounds) == 1
    journal = cp.read_journal(folder / cp.JOURNAL)
    past = [line["over_limits"] for line in journal if line["over_limits"]]
    assert past == [{"g2-quad1": {"level_rate_mps": 9.0}}]
    text = (folder / "report.md").read_text(encoding="utf-8")
    assert "past a declared limit: c-005" in text


def test_evaluation_past_a_limit_is_reported_and_goes_on(
    folder: Path, rounds: FakeRounds
) -> None:
    fast = good()
    fast["vehicles"]["g2-quad1"]["over_limits"] = ["level_rate_mps"]
    rounds.change = lambda name, attempt: fast if name == "r-001" else None
    cp.Campaign(folder, rounds).run_session()
    assert cp.Campaign(folder, rounds).run_session() == cp.ALL_DONE


def test_changed_code_does_not_go_on(
    folder: Path, rounds: FakeRounds, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cp, "code_digest", lambda **_k: "other")
    with pytest.raises(cp.CampaignError, match="changed since"):
        cp.Campaign(folder, rounds).run_session()


def test_full_disk_stops_before_a_session(
    folder: Path, rounds: FakeRounds, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cp, "FREE_GIB", 1e9)
    with pytest.raises(cp.CampaignError, match="GiB free"):
        cp.Campaign(folder, rounds).run_session()
    assert not rounds.rounds


def test_damaged_copy_keeps_the_record(
    folder: Path,
    rounds: FakeRounds,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def damage(source: Path, copy: Path) -> None:
        copy.write_bytes(source.read_bytes()[:-1])

    monkeypatch.setattr(cp.shutil, "copyfile", damage)
    campaign = cp.Campaign(folder, rounds)
    assert campaign.run_session(tmp_path) == cp.SESSION_DONE
    assert len(list((folder / "records").glob("*.mcap"))) == 6
    log = (folder / cp.MESSAGES).read_text(encoding="utf-8")
    assert "is damaged" in log


def test_a_campaign_is_never_replaced(folder: Path) -> None:
    with pytest.raises(cp.CampaignError, match="already a campaign"):
        cp.Campaign.create(folder, SEED, SIZE, "test")
    with (
        cp.only_one(folder),
        pytest.raises(cp.CampaignError, match="already running"),
        cp.only_one(folder),
    ):
        pass


def test_reasons_to_fly_again() -> None:
    assert cp.problems(good()) == []
    bad = good()
    bad["vehicles"]["g1-boat1"]["real_time_factor"] = 0.98
    bad["frame_p99_ms"], bad["overruns"] = 130.0, 4
    assert len(cp.problems(bad)) == 2


def test_flight_without_true_verdicts_is_flown_again() -> None:
    """A hole after the last frame also leaves the judge without a verdict."""
    blind = good()
    blind["verdicts"]["g1-area"] = {
        "met": None,
        "reason": "no true state of g1-boat1 from 302.01 to 302.30 s",
        "when": [],
    }
    assert cp.problems(blind) == [
        "1 objectives without the true state they need"
    ]


def test_command_line(
    tmp_path: Path,
    rounds: FakeRounds,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = tmp_path / "cli"
    new = ["new", str(folder), "--rehearsal", "--seed"]
    assert cp.main([*new, "12"]) == cp.ERROR
    assert cp.main([*new, SEED]) == 0
    assert "10 flights in 2 sessions" in capsys.readouterr().out
    monkeypatch.setattr(cp.Campaign.__init__, "__defaults__", (rounds, None))
    assert cp.main(["run", str(folder), "--copy-to", "/nowhere"]) == 4
    assert cp.main(["run", str(folder)]) == cp.SESSION_DONE
    assert cp.main(["run", str(folder)]) == cp.ALL_DONE
    assert cp.main(["report", str(folder)]) == 0
    assert cp.main(["run", str(tmp_path / "none")]) == cp.NOT_READY
