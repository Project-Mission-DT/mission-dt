"""A recorded mission, live and with links applied afterwards (ADR 0009)."""

from __future__ import annotations

import json
import threading
import time
import tomllib

import paho.mqtt.client as mqtt
import pytest

from mission_dt.agents import BASE_LAT, BASE_LON, VirtualAgent, derive_seed
from mission_dt.core import MissionDT
from mission_dt.link import parse_link_config
from mission_dt.mission import parse_mission
from mission_dt.record import RecordHeader
from mission_dt.record.__main__ import judge_record, truth_text
from mission_dt.record.reader import MissionRecord, load_record
from mission_dt.record.received import received
from mission_dt.record.recorder import MissionRecorder

pytestmark = pytest.mark.usefixtures("broker")

SEED = 11
MISSION = """
schema = 1

[mission]
id = "integration"
duration_s = 3
origin_deg = [-30.0577, -51.1729]
telemetry_period_s = 0.12

[vehicle_classes.boat]
domain = "surface"
position_error_m = 1.0
speed_mps = 2.0
drift_mps = 0.0

[vehicle_classes.quad]
domain = "aerial"
position_error_m = 1.0
speed_mps = 12.0
drift_mps = 0.0
altitude_error_m = 1.0
vertical_rate_mps = 2.0

[[vehicles]]
id = "itr0"
class = "boat"

[[vehicles]]
id = "itr1"
class = "quad"

[[vehicles]]
id = "itr2"
class = "quad"

# The agents start within 0.001 degrees (111 m) of the origin.
[regions.around]
vertices_m = [[-200, -200], [200, -200], [200, 200], [-200, 200]]

[[levels]]
name = "only"
ranking = ["area", "low-flight"]

[objectives.area]
type = "stay_inside"
scope = "mission"
region = "around"

# The quadcopters start at 10 m and are sent to 20 m.
[objectives.low-flight]
type = "keep_between"
scope = "mission"
domain = "aerial"
quantity = "altitude"
max = 10.5
"""
NAMES = ("itr0", "itr1", "itr2")
CONDITIONS = {
    "link": {
        "up": {
            "loss": "gilbert_elliott",
            "p_gb": 0.2,
            "p_bg": 0.4,
            "delay_ms": 40.0,
            "jitter_ms": 30.0,
            "outages": [{"start_s": 1.0, "end_s": 1.6}],
        }
    },
    "faults": [
        {"vehicle": 0, "kind": "frozen", "start_s": 2.0},
        {"vehicle": 1, "kind": "stuck", "start_s": 2.0},
        {"vehicle": 2, "kind": "late", "start_s": 2.0, "age_ms": 100.0},
    ],
}


@pytest.fixture(scope="module")
def mission(
    broker: None, tmp_path_factory: pytest.TempPathFactory
) -> tuple[MissionRecord, dict[tuple[str, int], dict]]:
    """Run three agents and the core; return the record and what arrived."""
    path = tmp_path_factory.mktemp("record") / "mission.mcap"
    config = parse_link_config(CONDITIONS)
    domains = {n: "aerial" if i else "surface" for i, n in enumerate(NAMES)}
    declared = parse_mission(tomllib.loads(MISSION))
    header = RecordHeader(
        mission_id=declared.id,
        mission_digest=declared.digest,
        seed=SEED,
        vehicles={
            n: {"domain": d, "kind": "virtual"} for n, d in domains.items()
        },
        conditions=CONDITIONS,
    )
    arrived: dict[tuple[str, int], dict] = {}
    lock = threading.Lock()

    def on_message(
        cli: mqtt.Client, userdata: object, msg: mqtt.MQTTMessage
    ) -> None:
        body = json.loads(msg.payload)
        with lock:
            arrived[(msg.topic.split("/")[2], body["seq"])] = body

    listener = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2, client_id="itr-listen"
    )
    listener.on_message = on_message
    listener.connect("127.0.0.1", 1883)
    for name in NAMES:
        listener.subscribe(f"missiondt/agents/{name}/telemetry", qos=0)
    listener.loop_start()
    with MissionRecorder(path, header, MISSION) as recorder:
        core = MissionDT(recorder=recorder)
        links = [config.for_vehicle(i, n, SEED) for i, n in enumerate(NAMES)]
        agents = [
            VirtualAgent(
                name,
                domain=domains[name],
                duration_s=4.0,
                seed=derive_seed(SEED, i),
                link=links[i],
                recorder=recorder,
            )
            for i, name in enumerate(NAMES)
        ]
        time.sleep(0.5)
        t0 = time.time()
        recorder.start(t0)
        for link, agent in zip(links, agents, strict=True):
            assert link is not None
            link.start(t0)
            agent.start()
        goals = dict.fromkeys(NAMES, (BASE_LAT, BASE_LON, 20.0))
        core.run(3.5, goals=goals)
        for agent in agents:
            agent.join(timeout=20.0)
    time.sleep(0.3)
    listener.loop_stop()
    listener.disconnect()
    return load_record(path), arrived


def test_links_applied_afterwards_give_what_arrived(
    mission: tuple[MissionRecord, dict[tuple[str, int], dict]],
) -> None:
    record, arrived = mission
    config = parse_link_config(CONDITIONS)
    offline = {
        (m.vehicle, m.seq): m.body for m in received(record, config, SEED)
    }
    sent = sum(len(m) for m in record.telemetry.values())
    assert 0 < len(offline) < sent
    assert offline == arrived


def test_the_true_state_is_complete_and_matches_the_measurements(
    mission: tuple[MissionRecord, dict[tuple[str, int], dict]],
) -> None:
    record, _ = mission
    assert record.complete
    for name in NAMES:
        truth = {s.t: s for s in record.truth[name]}
        assert len(truth) > 150  # 50 Hz during 4 s
        for body in record.telemetry[name]:
            state = truth[body["t_meas"]]  # measured from this very state
            lat, lon, alt = body["gps"]
            assert lat == pytest.approx(state.lat, abs=1e-5)
            assert lon == pytest.approx(state.lon, abs=1e-5)
            assert alt == pytest.approx(state.alt, abs=1.0)


def test_commands_are_recorded_in_order(
    mission: tuple[MissionRecord, dict[tuple[str, int], dict]],
) -> None:
    record, _ = mission
    for name in NAMES:
        numbers = [c["seq"] for c in record.commands[name]]
        assert len(numbers) > 5  # they start when telemetry arrives
        assert numbers == list(range(1, len(numbers) + 1))


def test_the_judge_reads_the_mission_from_the_record(
    mission: tuple[MissionRecord, dict[tuple[str, int], dict]],
) -> None:
    record, _ = mission
    truths = judge_record(record)
    assert truths["area"].met is True, truths["area"].reason
    flight = truths["low-flight"]
    assert flight.met is False
    for violation in flight.violations:
        (vehicle,) = violation.vehicles
        first = next(
            s.t - record.t0 for s in record.truth[vehicle] if s.alt > 10.5
        )
        # one step of the vehicle before the first state above the limit
        assert first - 0.05 < violation.start_s <= first
        assert violation.end_s == 3.0
    assert "low-flight: VIOLATED" in truth_text(truths)
