"""Room that the objectives leave (mission_dt.mission.feasibility)."""

from __future__ import annotations

import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

import pytest

from mission_dt.mission import check_mission, load_mission, parse_mission
from mission_dt.mission.cli import main
from mission_dt.mission.feasibility import (
    CONTRADICTION,
    NEVER_SURE,
    NOT_GUARANTEED,
    distance_slack,
)
from mission_dt.mission.spec import Limits

ROOT = Path(__file__).resolve().parents[2]
MISSIONS = sorted((ROOT / "configs" / "missions").glob("*.toml"))
SURVEY = ROOT / "configs" / "missions" / "river-survey.toml"

BOAT = Limits(position_error_m=3, speed_mps=2.5, drift_mps=1)
FLAT_QUAD = Limits(position_error_m=3, speed_mps=12, drift_mps=5)
QUAD = Limits(3, 12, 5, altitude_error_m=3, vertical_rate_mps=2)

Data = dict[str, Any]


@pytest.fixture
def data() -> Data:
    return tomllib.loads(SURVEY.read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    ("first", "second", "age", "slack"),
    [
        (BOAT, BOAT, 0.245, 14.1),
        (BOAT, BOAT, 2.0, 26.4),
        (BOAT, FLAT_QUAD, 0.245, 17.4),
        (BOAT, FLAT_QUAD, 2.0, 53.4),
        (FLAT_QUAD, FLAT_QUAD, 0.245, 22.4),
        (FLAT_QUAD, FLAT_QUAD, 2.0, 82.0),
    ],
)
def test_slack_table_of_the_formal_model(
    first: Limits, second: Limits, age: float, slack: float
) -> None:
    """Horizontal distances, as in the table of the formal model."""
    assert distance_slack(first, second, age, 0.12) == pytest.approx(
        slack, abs=0.05
    )


def test_altitude_asks_for_more_slack() -> None:
    assert distance_slack(QUAD, QUAD, 0.245, 0.12) == pytest.approx(
        27.4, abs=0.05
    )


def test_radii_of_the_sets() -> None:
    assert BOAT.horizontal_radius(2.0) == pytest.approx(10)
    assert QUAD.horizontal_radius(2.0) == pytest.approx(37)
    assert QUAD.radius("altitude", 2.0) == pytest.approx(7)
    fast = Limits(3, 12, 5, velocity_error_mps=0.5, acceleration_mps2=5)
    assert fast.horizontal_radius(2.0) == pytest.approx(14)
    assert fast.horizontal_radius(15.0) == pytest.approx(258)  # rate set
    late = Limits(3, 12, 5, clock_error_s=0.1)
    assert late.horizontal_radius(2.0) == pytest.approx(38.7)


@pytest.mark.parametrize("path", MISSIONS, ids=lambda p: p.stem)
def test_examples_of_the_repository_are_ready(path: Path) -> None:
    assert check_mission(load_mission(path)) == ()


def test_early_arrival_asks_for_no_room_inside(data: Data) -> None:
    """To stay out of a small region before a time is always possible."""
    visit = data["objectives"]["reach-last-waypoint"]
    data["regions"]["last_waypoint"] = _square(12)
    early = check_mission(parse_mission(data))
    del visit["not_before_s"]
    assert early == check_mission(parse_mission(data))


def _square(size: float) -> dict[str, list[list[float]]]:
    return {"vertices_m": [[0, 0], [size, 0], [size, size], [0, size]]}


def test_region_smaller_than_the_uncertainty(data: Data) -> None:
    data["regions"]["last_waypoint"] = _square(6)
    findings = check_mission(parse_mission(data))
    (finding,) = [f for f in findings if f.objective != "low-battery"]
    assert finding.severity == NEVER_SURE
    assert finding.objective == "reach-last-waypoint"
    assert finding.room == pytest.approx(3, abs=0.01)
    assert finding.needed == pytest.approx(3 + 3.5 * 0.0625)


def test_region_that_is_sure_only_at_times(data: Data) -> None:
    # Half side of 7 m: more than 4.1 m, less than 2 x 3 + 17 x 0.245 m.
    data["regions"]["airspace"] = _square(14)
    findings = check_mission(parse_mission(data))
    assert {f.severity for f in findings} == {NOT_GUARANTEED}
    assert {f.about for f in findings} == {
        "quad1 in airspace",
        "quad2 in airspace",
    }


def test_narrow_polygon_with_a_wide_corner(data: Data) -> None:
    """An L of 21 m by 200 m: only the corner has room for a quadcopter."""
    data["regions"]["airspace"] = {
        "vertices_m": [
            [0, 0], [200, 0], [200, 200], [180, 200], [180, 20], [0, 20],
        ]
    }  # fmt: skip
    findings = check_mission(parse_mission(data))
    assert {f.objective for f in findings} == {"quads-in-airspace"}
    finding = findings[0]
    assert finding.severity == NOT_GUARANTEED
    assert finding.room > finding.needed
    assert finding.share is not None
    assert finding.share < 0.1


@pytest.mark.parametrize(
    ("width", "vehicle", "severities"),
    [
        (6, "boat1", {NEVER_SURE}),
        (13, "boat1", {NOT_GUARANTEED}),
        (14, "boat1", set()),
        (20, "quad1", {NOT_GUARANTEED}),
        (21, "quad1", set()),
    ],
)
def test_width_of_a_corridor(
    data: Data, width: float, vehicle: str, severities: set[str]
) -> None:
    data["regions"]["route"]["width_m"] = width
    data["objectives"]["follow-route"] = {
        "type": "stay_inside",
        "scope": "vehicle",
        "vehicle": vehicle,
        "region": "route",
    }
    findings = check_mission(parse_mission(data))
    assert {f.severity for f in findings} == severities


def test_a_tolerance_needs_a_sure_verdict_only_at_times(data: Data) -> None:
    escort = data["objectives"]["escort"]
    escort["max_distance_m"] = 55
    findings = check_mission(parse_mission(data))
    assert {f.severity for f in findings} == {NOT_GUARANTEED}
    escort["tolerance_s"] = 20
    assert check_mission(parse_mission(data)) == ()
    del data["objectives"]["keep-apart"]
    data["levels"][0].update(
        ranking=["boats-in-river", "quads-in-airspace"], importance=["equal"]
    )
    # The band of the formation itself still gives the room.
    escort["max_distance_m"] = 30
    findings = check_mission(parse_mission(data))
    assert {(f.severity, f.room) for f in findings} == {(NEVER_SURE, 5.0)}


def test_formation_too_tight(data: Data) -> None:
    data["objectives"]["escort"]["max_distance_m"] = 30
    findings = check_mission(parse_mission(data))
    assert {f.objective for f in findings} == {"escort"}
    # Half a band of 10 m is below the 6.4 m of two fresh boat reports.
    assert findings[0].severity == NEVER_SURE
    assert findings[0].room == pytest.approx(5)


def test_objectives_that_contradict_each_other(data: Data) -> None:
    data["objectives"]["escort"].update(min_distance_m=5, max_distance_m=15)
    findings = check_mission(parse_mission(data))
    assert {f.severity for f in findings} == {CONTRADICTION}
    assert "at most 15 m, at least 20 m" in findings[0].about


def test_no_contradiction_when_the_windows_are_apart(data: Data) -> None:
    data["objectives"]["escort"].update(
        min_distance_m=5, max_distance_m=80, windows_s=[[150, 300]]
    )
    del data["objectives"]["escort"]["maneuvers_s"]
    data["objectives"]["keep-apart"].update(
        distance_m=80, windows_s=[[0, 140]]
    )
    assert check_mission(parse_mission(data)) == ()


def test_altitude_band_and_signal_band(data: Data) -> None:
    camera = data["objectives"]["camera-altitude"]
    camera["max"] = 20
    findings = check_mission(parse_mission(data))
    assert {f.severity for f in findings} == {NEVER_SURE}
    camera.update(quantity="battery", min=13.9, max=14.1)
    findings = check_mission(parse_mission(data))
    assert {(f.severity, f.unit) for f in findings} == {(NEVER_SURE, "")}


def test_command_line(tmp_path: Path, data: Data) -> None:
    out = subprocess.run(
        [sys.executable, "-m", "mission_dt.mission", str(SURVEY)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert out.returncode == 0, out.stderr
    assert "Level 1, safety" in out.stdout
    assert "enough room" in out.stdout


def test_exit_status(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    text = SURVEY.read_text(encoding="utf-8")
    tight = tmp_path / "tight.toml"
    tight.write_text(
        text.replace("max_distance_m = 90", "max_distance_m = 25"),
        encoding="utf-8",
    )
    assert main([str(tight)]) == 1
    assert "NEVER SURE: escort" in capsys.readouterr().out
    loose = tmp_path / "loose.toml"
    loose.write_text(
        text.replace("max_distance_m = 90", "max_distance_m = 55"),
        encoding="utf-8",
    )
    assert main([str(loose)]) == 0
    assert "NOT GUARANTEED: escort" in capsys.readouterr().out
    narrow = tmp_path / "narrow.toml"
    narrow.write_text(
        text.replace(
            "[[-250, -200], [250, -200], [250, 200], [-250, 200]]",
            "[[0, 0], [200, 0], [200, 200], [180, 200], [180, 20], [0, 20]]",
        ),
        encoding="utf-8",
    )
    assert main([str(narrow)]) == 0
    assert "of its area leaves the 10.2 m needed" in capsys.readouterr().out
    assert main([str(tmp_path / "none.toml")]) == 2
    assert "cannot read" in capsys.readouterr().err
