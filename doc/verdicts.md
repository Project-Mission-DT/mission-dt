# Verdicts while the mission runs

`mission_dt/monitor` says, for each objective of a mission, whether it
holds, is violated or is not known, from the telemetry that arrived
(ADR 0012). A definite verdict is guaranteed while the vehicles respect
the limits that the mission declares, whatever the link does.

```python
from mission_dt.mission import load_mission
from mission_dt.monitor import Monitor, Report, status

mission = load_mission("configs/missions/x1.toml")
monitor = Monitor(mission)

# At each frame: the time of the mission and the reports that arrived.
report = Report(tau=0.12, seq=1, east=-500.0, north=-150.0, altitude=0.0)
monitor.frame(0.125, [("g1-boat1", report)])

monitor.now("g1-area")  # 1 holds, 0 not known, -1 violated
monitor.why("g1-area")  # reason, when it is not known
monitor.so_far("g1-area")  # until when it is confirmed, and what is open
monitor.verdict("g1-area")  # about the whole mission

status(mission, {name: monitor.verdict(name) for name in mission.objectives})
```

`now` is None when nothing is asked at that moment, for example before the
deadline of a place that was not reached yet.

## Reasons for "not known"

| Reason | Meaning | What helps |
| --- | --- | --- |
| `ALARM` | two reports contradict the declared limits | find the fault |
| `NO_DATA` | nothing was received from a vehicle involved | restore the link |
| `OLD_DATA` | a fresh report from the same place would settle it | a new message |
| `NEAR_LIMIT` | not even a fresh report would settle it | more room |

## How likely an unknown objective is met

An unknown verdict can come with a confidence (ADR 0013). It needs
deviations measured in calibration flights:

```python
from mission_dt.monitor.calibration import deviations_from, joined
from mission_dt.monitor.confidence import Confidence, Measured

deviations = joined(
    deviations_from(mission, tracks, reports, instants, name)
    for name, tracks, reports, instants in flights
)
confidence = Confidence(monitor, Measured(mission, deviations))

confidence.now("g1-area")  # Chance(low=0.7, high=0.9), or None
confidence.so_far("g1-area")  # from the start until now
```

For one vehicle or one pair, `low` and `high` are equal. For several, the
two are the limits that always hold, because what ties their errors is not
known. The answer is None for a definite verdict, while an alarm stands,
after a silence of more than 16 s, and when no measured deviation is
possible within the limits. `calibration.fit` learns a correction for each
kind of objective, which `Confidence` takes as `corrections`.

The number is good only in conditions like those of the calibration
flights: wind, current and moves, not hardware failures.

## Judging the flights of X1

Install this version only after the campaign ends: the campaign refuses to
go on when its code changes. Then each record is judged under the 13
conditions of the plan, by the twin and by three simpler methods. The twin
judges it again with a position error of 0.5 m, and the condition with a
real receiver is repeated with an error that changes faster and with one
that changes more slowly:

```bash
python -m experiments.x1.evaluate calibrate <campaign folder> <folder of verdicts>
python -m experiments.x1.evaluate run <campaign folder> <folder of verdicts>
python -m experiments.x1.evaluate report <folder of verdicts>
```

The campaign folder has `results/` and `records/`. In the copy that
`run_x1.ps1` leaves on Windows, extract `results.zip` in that folder
first. `calibrate` learns the confidence from the calibration flights, and
`run` judges every flight with it. One file is written for each flight, so
the same command goes on after an interruption. A flight takes a few
minutes; `--jobs` says how many are judged side by side, each
with about 1 GB of memory. The report refuses to mix flights judged by
different versions of the code.

The outage of each group falls where the plan of the flight says
(`doc/x1.md`). The results stay out of this repository until the paper is
accepted (ADR 0007).
