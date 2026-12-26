# Simulated flights and load test

Missions can be flown by ArduPilot simulators, one per vehicle, on one
Linux computer or in WSL2 (ADR 0010). The load test says how many
missions of 15 vehicles the computer flies at the same time.

## Prepare the computer

Once, about 2 GB on the disk, no root needed:

```bash
bash scripts/setup_ardupilot.sh
```

It needs `git`, `gcc`, `g++`, Python 3.11 or newer and Mosquitto. The
simulators go to `~/ardupilot-4.7.1/bin`, and the Python environment that
runs them to `~/ardupilot-4.7.1/venv`. The variable `MDT_ARDUPILOT` gives
another folder of simulators.

Ubuntu 26.04 lets Mosquitto read its configuration only from
`/etc/mosquitto` (AppArmor). If a flight stops with `the broker did not
start` and `Unable to open config file`, add a rule for the folder of the
repository, here `/home/me/mission-dt`:

```bash
echo "file /home/me/mission-dt/** rw," | sudo tee /etc/apparmor.d/local/mosquitto
sudo apparmor_parser -r /etc/apparmor.d/mosquitto
```

## Load test

```bash
bash scripts/run_load_test.sh --quick    # about 5 minutes
bash scripts/run_load_test.sh            # about 50 minutes
```

It runs two experiments and packs their results into
`~/mission-dt-load-<date>-<time>.zip`:

1. **Model check:** wind and water current act on the vehicles as
   configured (`experiments/specs/model-check.toml`).
2. **Load test:** 1, 2, 4, 6, 8 and 10 missions of 15 vehicles side by
   side, 5 minutes each (`experiments/specs/load-test.toml`).

A level that fails its limits is a result: it is how the test finds the
largest number of missions. The script ends with status 0 when the test
ran to its end.

| Measure | Limit | Why |
| --- | --- | --- |
| `real_time_min` | at least 0.99 | the slowest simulator keeps up with the clock |
| `truth_gap_max_ms` | at most 100 | above it the judge gives no verdict |
| `unsettled` | 0 | every objective gets a true verdict |
| `frame_p99_ms`, `overruns` | 125 ms, 0 | the core is on time |

`late_p99_ms` has no limit. The true state is dated by its arrival, and
this is the error of that time.

## Fly one mission

```bash
~/ardupilot-4.7.1/venv/bin/python -m mission_dt.sitl.flight \
    configs/missions/three-groups.toml \
    configs/flights/three-groups.toml \
    results/scratch/flight --duration 60
```

The folder receives the record (`mission.mcap`), the measures
(`result.json`) and the log of each simulator. `python -m
mission_dt.record results/scratch/flight/mission.mcap --judge` shows what
really happened.

`--parameters` sets ArduPilot parameters by domain, for example a wind of
5 m/s that comes from the south:
`'{"aerial": {"SIM_WIND_SPD": 5, "SIM_WIND_DIR": 180, "SIM_WIND_T": 1}}'`.
The current of the boats is `SIM_TIDE_SPEED` and `SIM_TIDE_DIR`, also the
direction it comes from.

## Routes

A routes file gives each vehicle of the mission a closed list of points,
in metres east and north of the mission's origin:

```toml
[routes.g1-quad1]
altitude_m = 20
points_m = [[-270, 0], [-285, 26], [-315, 26]]
```

The vehicle starts at the first point and repeats the route until the
mission ends. Boats have no altitude. The quadcopters take off before the
mission starts.

## Tracks

A track gives the place of a vehicle at each time, so what happens in a
flight, and when, is known before it starts. Between two rows the vehicle
moves in a straight line:

```toml
[tracks.g1-quad1]
# time (s), east (m), north (m), altitude (m)
rows = [[0, 0, 0, 20], [10, 50, 0, 20], [30, 50, 0, 60]]
signals.battery = [[0, 16.2], [300, 13.1]]  # time (s), value
```

A file has routes or tracks, not both. A track gives every signal that the
mission declares for the vehicle. Experiment X1 writes its tracks by itself
(`doc/x1.md`).
