"""
Virtual agents: vehicle-level emulators of a drone (aerial) or a vessel
(surface). From the Mission-DT viewpoint a virtual agent behaves as a
physical one: both publish z_k^t on missiondt/agents/<id>/telemetry and
consume u_k^t from missiondt/agents/<id>/actuation.

Each agent steps its kinematic model at SENSOR_HZ (50 Hz) and publishes
one of every PUBLISH_EVERY samples (8.33 Hz), or every sample (50 Hz) with
publish_every=1 (decimate=False).

With a link (mission_dt.link.VehicleLink, ADR 0006) the agent's telemetry
and the commands it receives pass through the emulated link of the
vehicle, and its faults (late, frozen, stuck, silent) apply; without one
the agent runs exactly as in Paper 1. With a recorder
(mission_dt.record.MissionRecorder, ADR 0009) it hands over its true state
at every step and its telemetry before any fault or loss.
"""

import json
import math
import random
import socket
import threading
import time

import paho.mqtt.client as mqtt

from .record.format import TrueState

SENSOR_HZ = 50.0  # native IMU/estimator sampling rate
CLIMB_MPS = 2.0  # vertical speed of a full climb command
PUBLISH_EVERY = 6  # publish one of every six samples: 50 Hz / 6 = 8.33 Hz
# Boolean field of the result files that records the publication rate
# (true: 8.33 Hz, false: 50 Hz).
RESULT_RATE_FIELD = "decimate"
# Option of the experiment scripts that publishes every 50 Hz sample.
PUBLISH_ALL_FLAGS = ("--publish-all",)


def publish_all_requested(argv):
    """True when argv holds the option that publishes every 50 Hz sample."""
    return any(a in PUBLISH_ALL_FLAGS for a in argv)


BASE_LAT, BASE_LON = -30.0577, -51.1729  # Porto Alegre test area


def derive_seed(base_seed, index):
    """Seed of agent number ``index`` in a trial seeded with ``base_seed``.

    Returns None when ``base_seed`` is None (unseeded run, as in Paper 1).
    Distinct agents of one trial get distinct seeds while index < 100000.
    """
    if base_seed is None:
        return None
    return int(base_seed) * 100_000 + int(index)


class VirtualAgent(threading.Thread):
    """Emulated aerial or surface vehicle that talks MQTT like a real one.

    decimate=True publishes one of every PUBLISH_EVERY samples (8.33 Hz)
    and decimate=False every 50 Hz sample; publish_every (6 or 1)
    overrides decimate. seed makes the start position, heading, sensor
    noise and simulated loss reproducible (None: unseeded). link is the
    vehicle's emulated link (mission_dt.link.VehicleLink; None: none).
    recorder keeps the true state and the telemetry of the mission
    (mission_dt.record.MissionRecorder; None: nothing is kept).
    """

    def __init__(
        self,
        agent_id,
        domain="surface",
        host="127.0.0.1",
        decimate=True,
        duration_s=30.0,
        jitter=True,
        loss=0.0,
        publish_every=None,
        seed=None,
        link=None,
        recorder=None,
    ):
        super().__init__(daemon=True)
        if publish_every is None:
            publish_every = PUBLISH_EVERY if decimate else 1
        self._init_state(
            agent_id, domain, publish_every, duration_s, jitter, loss, seed
        )
        self.link = link
        self.recorder = recorder

        self.cli = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id=agent_id,
            protocol=mqtt.MQTTv5,
        )
        self.cli.on_message = self._on_act
        self.cli.connect(host, 1883)
        # disable Nagle on the client socket: paho does not set TCP_NODELAY
        self.cli.socket().setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.cli.subscribe(f"missiondt/agents/{agent_id}/actuation", qos=0)
        self.cli.publish(
            f"missiondt/agents/{agent_id}/register",
            json.dumps({"domain": domain, "kind": "virtual"}),
            qos=1,
            retain=True,
        )
        self.cli.loop_start()

    # state of the emulated vehicle and metrics, independent of the transport
    # (E5 reuses it with a ROS 2 transport, experiments/run_e5.py).
    # publish_every: 6 (8.33 Hz) or 1 (50 Hz); True and False stand for
    # 6 and 1. seed: integer for a reproducible agent, None for unseeded.
    def _init_state(
        self,
        agent_id,
        domain,
        publish_every,
        duration_s,
        jitter,
        loss,
        seed=None,
    ):
        self.aid, self.domain = agent_id, domain
        # one generator per agent: start state, sensor noise, simulated loss
        self.seed = seed
        self.rng = random.Random(seed)
        if isinstance(publish_every, bool):
            publish_every = PUBLISH_EVERY if publish_every else 1
        self.publish_every = int(publish_every)
        self.loss = loss  # simulated network loss probability
        self.lost_msgs = 0
        self.truth_log = []  # (t, lat, lon, yaw) ground truth
        self.duration = duration_s
        self.jitter = jitter
        # physical state (ground truth of the emulated vehicle)
        self.lat = BASE_LAT + self.rng.uniform(-1e-3, 1e-3)
        self.lon = BASE_LON + self.rng.uniform(-1e-3, 1e-3)
        self.alt = 0.0 if domain == "surface" else 10.0
        self.yaw = self.rng.uniform(-math.pi, math.pi)
        self.speed = 0.0
        self.vb = 18.5
        self.tau, self.alpha, self.climb = 0.0, 0.0, 0.0
        self.seq = 0
        self.bytes_out = 0
        self.msgs_out = 0
        self.t_first_pub = None  # publication window (rates use it)
        self.t_last_pub = None
        self.act_latencies = []  # DT actuation publish -> agent apply (s)
        # neighbor telemetry pub -> corrective actuation here (s)
        self.swarm_latencies = []
        # emulated link of the vehicle (ADR 0006); None: Paper 1 behaviour
        self.link = None
        self.recorder = None  # record of the mission (ADR 0009)
        self.act_seqs = []  # seq of every command applied, in order
        self._down_count = 0  # commands received (index without seq)
        self._pub_lock = threading.Lock()

    # actuation u_k^t from the Mission-DT (two-way channel: DT -> twin)
    def _on_act(self, cli, ud, msg):
        a = json.loads(msg.payload)
        if self.link is None:
            self._apply_act(a, time.time())
            return
        self._down_count += 1
        seq = a.get("seq")
        index = seq if isinstance(seq, int) and seq >= 1 else self._down_count
        self.link.receive_down(
            index, lambda a=a: self._apply_act(a, time.time())
        )

    def _apply_act(self, a, now):
        self.act_latencies.append(now - a["t_pub"])
        self.act_seqs.append(a.get("seq"))
        if a.get("avoid") and a.get("trig_t"):
            self.swarm_latencies.append(now - a["trig_t"])
        self.tau, self.alpha = a["tau"], a["alpha"]
        self.climb = a.get("climb", 0.0)

    # simple kinematic model (differential-thrust vessel / quadplane)
    def _step(self, dt):
        vmax = 2.0 if self.domain == "surface" else 12.0
        self.speed += (self.tau * vmax - self.speed) * min(1.0, 1.5 * dt)
        self.yaw += (
            self.alpha * (0.6 if self.domain == "surface" else 1.5) * dt
        )
        dist = self.speed * dt
        self.lat += dist * math.cos(self.yaw) / 111_320.0
        self.lon += (
            dist
            * math.sin(self.yaw)
            / (111_320.0 * math.cos(math.radians(self.lat)))
        )
        if self.domain == "aerial":
            self.alt = max(0.0, self.alt + self.climb * CLIMB_MPS * dt)
        self.vb -= 0.00005 * (1 + self.tau) * dt * 60

    # true state at time t, for the record of the mission
    def true_state(self, t):
        aerial = self.domain == "aerial"
        return TrueState(
            t=t,
            lat=self.lat,
            lon=self.lon,
            alt=self.alt,
            yaw=self.yaw,
            v_east=self.speed * math.sin(self.yaw),
            v_north=self.speed * math.cos(self.yaw),
            v_up=self.climb * CLIMB_MPS if aerial else 0.0,
            signals={"battery": self.vb},
        )

    # t_meas: time of the state that the sensors read (now by default)
    def _telemetry(self, t_meas=None):
        n = (lambda s: self.rng.gauss(0, s)) if self.jitter else (lambda s: 0)
        t_pub = time.time()
        return {
            "t_pub": t_pub,
            "t_meas": t_pub if t_meas is None else t_meas,
            "seq": self.seq,
            "gps": [self.lat + n(1e-6), self.lon + n(1e-6), self.alt + n(0.1)],
            "att": [n(0.01), n(0.01), self.yaw + n(0.005)],
            "vel": [
                self.speed + n(0.02),
                n(0.02),
                self.climb if self.domain == "aerial" else n(0.01),
            ],
            "imu": [
                n(0.05),
                n(0.05),
                9.81 + n(0.05),
                n(0.01),
                n(0.01),
                n(0.01),
            ],
            "mag": [22.0 + n(0.2), -8.0 + n(0.2), -12.0 + n(0.2)],
            "baro": [101_325 + n(5), 24.0 + n(0.05)],
            "vb": self.vb,
            "ib": 1.2 + 6.0 * self.tau + n(0.05),
        }

    def _publish_telemetry(self, p):
        with self._pub_lock:
            self.cli.publish(
                f"missiondt/agents/{self.aid}/telemetry", p, qos=0
            )
            self.bytes_out += len(p)
            self.msgs_out += 1
            now_pub = time.time()
            if self.t_first_pub is None:
                self.t_first_pub = now_pub
            self.t_last_pub = now_pub

    def run(self):
        period = 1.0 / SENSOR_HZ
        decim = self.publish_every
        tick, t_next = 0, time.monotonic()
        t_end = t_next + self.duration
        while time.monotonic() < t_end:
            self._step(period)
            t_state = time.time()
            self.truth_log.append((t_state, self.lat, self.lon, self.yaw))
            if self.recorder is not None:
                self.recorder.truth(self.aid, self.true_state(t_state))
            if tick % decim == 0:
                self.seq += 1
                if self.loss > 0.0 and self.rng.random() < self.loss:
                    self.lost_msgs += 1  # dropped by the "network"
                elif self.link is not None:
                    # the noise is drawn before the faults apply, so it
                    # stays that of the same agent without them
                    body = self._telemetry(t_state)
                    if self.recorder is not None:
                        self.recorder.telemetry(self.aid, body)
                    p = json.dumps(self.link.reported(body))
                    self.link.send_up(
                        self.seq,
                        lambda p=p: self._publish_telemetry(p),
                        body["t_pub"],
                    )
                else:
                    body = self._telemetry(t_state)
                    if self.recorder is not None:
                        self.recorder.telemetry(self.aid, body)
                    p = json.dumps(body)
                    self.cli.publish(
                        f"missiondt/agents/{self.aid}/telemetry", p, qos=0
                    )
                    self.bytes_out += len(p)
                    self.msgs_out += 1
                    now_pub = time.time()
                    if self.t_first_pub is None:
                        self.t_first_pub = now_pub
                    self.t_last_pub = now_pub
            tick += 1
            t_next += period
            s = t_next - time.monotonic()
            if s > 0:
                time.sleep(s)
            else:
                t_next = time.monotonic()
        # hand over the messages still on their way through the link
        if self.link is not None:
            self.link.close()
        # deregister: clear our retained registration so no ghost remains
        self.cli.publish(
            f"missiondt/agents/{self.aid}/register",
            payload=b"",
            qos=1,
            retain=True,
        )
        time.sleep(0.1)
        self.cli.loop_stop()
        self.cli.disconnect()
