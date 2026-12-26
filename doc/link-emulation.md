# Link emulation and vehicle faults

Package P1 emulates the link between each vehicle and the ground inside
the vehicle's MQTT client (ADR 0006): the virtual agents
(`mission_dt/agents.py`) and the MAVLink-to-MQTT adapter
(`mission_dt/mavlink_adapter.py`). The code is `mission_dt/link.py`.

Each vehicle has two links:

- `up`: its telemetry, vehicle to ground;
- `down`: the commands of the core, ground to vehicle.

The core, the broker and the model see only what the links let through.
With no link configuration, every client runs exactly as in Paper 1 and
no extra thread starts, so X0 measures the same code.

## Fates

The fate of message `i` of a link (delivered or lost, and its delay)
comes from two generators, one for losses and one for delays, seeded by
the trial seed, the vehicle and the direction. The index `i` is the
message's sequence number (`seq` of the telemetry, `seq` of the commands
since AsyncAPI 1.1.0), so the fate does not depend on timing: every
method compared on a seed meets the same losses, on any machine.

A link decides in this order:

1. a silent fault of the vehicle (up link only);
2. a partition window;
3. an outage window;
4. the loss model;
5. the delay, plus the age of a late fault (up link only).

The loss and delay of every index are drawn even when a window or a
fault decides the fate, so the other messages keep theirs. Windows count
seconds from the start of the trial.

Messages with a positive delay are handed over by one delivery thread
per vehicle, at about 1 ms precision on Linux. Different delays can
reorder messages. With every delay at zero no thread starts and
messages pass in the sender's thread.

## Configuration

The configuration goes in the experiment specification, under
`[parameters.link]` and `[[parameters.faults]]`. Vehicles are numbered
from 0, in the order the trial creates them. Unknown keys are errors, and
the whole configuration is checked when the specification is read.

```toml
[parameters.link.up]
loss = "bernoulli"      # none, bernoulli, gilbert_elliott or trace
p = 0.1                 # bernoulli: probability of losing a message
delay_ms = 40.0         # base delay
jitter_ms = 20.0        # uniform in [delay - jitter, delay + jitter], cut at 0
outages = [{ start_s = 2.0, end_s = 3.0 }]

[parameters.link.down]
loss = "gilbert_elliott"
p_gb = 0.05             # good to bad, per message
p_bg = 0.4              # bad to good, per message
loss_good = 0.0         # loss probability in the good state (default 0)
loss_bad = 1.0          # loss probability in the bad state (default 1)
delay_ms = 20.0

[[parameters.link.partitions]]   # an outage shared by a group
vehicles = [0, 1]
start_s = 3.5
end_s = 4.5
directions = ["up", "down"]      # default: both

[[parameters.faults]]
vehicle = 2
kind = "late"           # telemetry arrives age_ms later
start_s = 1.0           # end_s optional: to the end of the trial
age_ms = 300.0

[[parameters.faults]]
vehicle = 3
kind = "frozen"         # a program sends the last sample again
start_s = 2.5

[[parameters.faults]]
vehicle = 4
kind = "silent"         # sends nothing
start_s = 4.0
end_s = 6.0
```

Two faults repeat the state that the vehicle reported when they began,
with new `seq` and `t_pub`. With `frozen`, the time of the measurement
(`t_meas`) stands still, so the receiver can see that the data is old.
With `kind = "stuck"`, the sensor repeats its value while its clock runs:
`t_meas` advances and the receiver cannot see the fault (ADR 0009).

A trace replays a measured link (package P15):

```toml
[parameters.link.up]
loss = "trace"
trace = "experiments/traces/boat-1-up.csv"   # from the repository root
```

The trace is a CSV file with a header and the columns `delivered` (0 or
1) and `delay_ms`; row `i` gives the fate of message `i`. A trace gives
its own delays, so `delay_ms` and `jitter_ms` are not allowed with it.
Outages and partitions still apply. A trace shorter than the trial is an
error: the missing messages are recorded with the cause `trace_end` and
counted in the trial's link errors, never filled by repeating the trace.

A parameter or factor named with a dotted path overrides one value of
the table, for example a sweep of the up-link loss:

```toml
[factors]
"link.up.p" = [0.05, 0.1, 0.2]
```

## Link record

A trial with links writes `raw/<trial number>-links.csv`, one row per
message that passed through a link while its vehicle ran:

| Column | Meaning |
| --- | --- |
| `vehicle` | vehicle id |
| `direction` | `up` or `down` |
| `index` | sequence number of the message |
| `t_send` | when the message entered the link (Unix time, s) |
| `t_rel_s` | the same, in seconds from the start of the trial |
| `delivered` | 1 or 0 |
| `cause` | `delivered`, `loss`, `outage`, `partition`, `silent` or `trace_end` |
| `fault` | fault of the vehicle at that moment: `late`, `frozen`, `stuck`, `silent` or empty |
| `delay_ms` | planned delay of a delivered message |
| `t_deliver` | when the link handed the message over (Unix time, s) |

The links and faults can also be applied to a finished record of a
mission, without running it again (`doc/mission-record.md`).

## Link check

`experiments/specs/link-check.toml` runs the core with six agents and
every profile and fault above, and checks message by message that what
arrived matches the record (`record_mismatch` must be 0) and that the
median hand-over is within 5 ms of the planned delay:

```bash
python -m mission_dt.bench run experiments/specs/link-check.toml --quick
```

It needs the Mosquitto broker, as X0.

## MAVLink adapter

The adapter takes a link in Python (`MavlinkAdapter(..., link=...)`) and
discards commands older than `max_cmd_age_s` (default: one frame,
125 ms; on the command line, `--max-cmd-age-ms`). Its command line has
no link option yet: that comes with the SITL experiment X5.
