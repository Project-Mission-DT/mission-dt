# Record of a mission and true verdicts

A record keeps one mission in one file, so that it can be judged later as
many times as needed, under other losses and faults (ADR 0009). It holds
what each vehicle sent, what the core ordered and where each simulated
vehicle really was.

## Look at a record

```bash
python -m mission_dt.record mission.mcap
python -m mission_dt.record mission.mcap --judge
```

The first command shows the vehicles, the number of messages and the
largest gap in the true state. `--judge` also applies the objectives of
the mission to the true state and lists every violation, with its
vehicles, its start, its end, the time at which it became a fact and its
depth.

The exit status is 0, or 2 when the file cannot be read or judged. A
violated objective is a result, not an error.

## Write a record

Records need one more package, which is also part of `dev`:

```bash
python -m pip install -e ".[record]"
```

```python
import time
import tomllib
from pathlib import Path

from mission_dt.mission import parse_mission
from mission_dt.record import RecordHeader
from mission_dt.record.recorder import MissionRecorder

text = Path("configs/missions/river-survey.toml").read_text("utf-8")
mission = parse_mission(tomllib.loads(text))
header = RecordHeader(
    mission_id=mission.id,
    mission_digest=mission.digest,
    seed=1,
    vehicles={
        v.id: {"domain": v.domain, "kind": "virtual"}
        for v in mission.vehicles.values()
    },
)
with MissionRecorder("mission.mcap", header, text) as recorder:
    ...  # create MissionDT(recorder=recorder) and the vehicles
    recorder.start(time.time())  # instant zero of the mission
    ...  # run, and wait until every vehicle has stopped
```

- Give the same recorder to the core and to every vehicle.
- `vehicles` follows the order in which the vehicles are created. The
  losses of a vehicle depend on its place in it.
- The vehicles must run a little longer than the mission. An objective
  that lasts until the end is not settled by a record that ends before.
- The file is never replaced: a path that exists is an error.
- When the program is interrupted, the file can still be read, except for
  the last block of about 64 KiB.

## Content

| Topic | Message | Time |
| --- | --- | --- |
| `vehicles/<id>/telemetry` | the telemetry of the vehicle, before faults and links (`doc/asyncapi/`) | `t_pub` |
| `vehicles/<id>/truth` | the true state of the simulated vehicle, at 50 Hz | `t` |
| `vehicles/<id>/command` | the commands of the core, before the links | `t_pub` |
| `event` | `start`, `end` and other events | `t` |

The file also has the header (metadata `mission-dt-record`) and the
mission file (attachment `mission.toml`). A simulated flight also keeps the
planned routes (`tracks.toml`) and, in X1b, all that describes the flight
(`scenario.json`, see `doc/x1b.md`). Messages are JSON and times are Unix
seconds.

An event `environment` says what acts on a vehicle from that moment on: the
surface below it, the wind and the current that its simulator feels, with
the directions from which they come.

| Field of the true state | Meaning |
| --- | --- |
| `lat`, `lon` | position in degrees |
| `alt` | altitude above the mission's reference, in metres |
| `yaw` | heading in radians, clockwise from north |
| `roll`, `pitch` | attitude in radians; empty in the records made before X1b |
| `v_east`, `v_north`, `v_up` | velocity in m/s |
| `signals` | true value of other signals, such as `battery` |

## Links and faults over a record

```python
from mission_dt.link import parse_link_config
from mission_dt.record.reader import load_record
from mission_dt.record.received import received

record = load_record("mission.mcap")
config = parse_link_config({"link": {"up": {"loss": "bernoulli", "p": 0.2}}})
messages = received(record, config, seed=7)
```

`messages` is the telemetry that arrives, sorted by arrival. The fate of
each message is the one of a live run with the same configuration and
seed. `doc/link-emulation.md` describes the configuration.

## How the judge decides

- Between two true states a vehicle moves in a straight line at constant
  speed. Its altitude and signals change at a constant rate.
- The start and the end of a violation are solved for, so they are not
  rounded to the samples.
- Every violation counts, also one of a few milliseconds. The report says
  when it is shorter than a frame of the twin (125 ms), because the twin
  cannot confirm it then.
- The depth of a violation says how far the vehicle was from respecting
  the objective, in metres or in the unit of the signal. It is measured
  at steps of 5 to 20 ms. The twin confirms a violation only when it is
  deeper than the uncertainty of the telemetry.
- With a tolerance or a deadline, an instant is broken when its answer did
  not come in time. A vehicle that stays out for 5 s with a tolerance of
  3 s breaks the objective during the first 2 s of its departure, and this
  is a fact 3 s after it left.
- A place never reached breaks the objective during its whole window, and
  this is a fact at the end of the window.
- The border of a region belongs to it, and a vehicle exactly at the
  minimum distance is far enough.

An objective is *not settled* when the record ends before its window,
when more than 0.1 s passes without a true state, or when a signal has no
true value. The report gives the reason.
