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

## Judging the flights of X1

Install this version only after the campaign ends: the campaign refuses to
go on when its code changes. Then each record is judged under the 13 conditions of
the plan, by the twin and by three simpler methods, and again by the twin
with a position error of 0.5 m:

```bash
python -m experiments.x1.evaluate run <campaign folder> <folder of verdicts>
python -m experiments.x1.evaluate report <folder of verdicts>
```

The campaign folder has `results/` and `records/`. In the copy that
`run_x1.ps1` leaves on Windows, extract `results.zip` in that folder
first. One file is written for
each flight, so the same command goes on after an interruption. A flight
takes a few minutes; `--jobs` says how many are judged side by side, each
with about 1 GB of memory. The report refuses to mix flights judged by
different versions of the code.

The outage of each group falls where the plan of the flight says
(`doc/x1.md`). The results stay out of this repository until the paper is
accepted (ADR 0007).
