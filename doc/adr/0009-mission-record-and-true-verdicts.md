# 0009. Record of a mission and true verdicts

- Status: Accepted
- Date: 2026-12-25
- Package: P4 (minimal version, for Paper 2)

## Context

Experiment X1 compares what the twin says with what really happened,
under losses, outages and faults. It needs three things that the code
does not have: the true state of every vehicle, a record that keeps it
together with the messages, and a verdict that knows the truth.

The telemetry carries the time of its publication only. When a program
sends an old sample again, its publication time is new, so the age of the
data comes out too small.

Paper 2 needs a small part of the full package. This record covers that
part only.

## Decision

- **Time of the measurement:** the telemetry carries `t_meas`, the time
  at which the position was measured (AsyncAPI 1.2.0). The adapter
  computes it from the time stamp of the autopilot.
- **Two faults that repeat the state:** `frozen` sends the last sample
  again, so `t_meas` stands still. `stuck` is a sensor that repeats its
  value while its clock runs, so `t_meas` advances and the receiver
  cannot see the fault.
- **Record:** one MCAP file for each mission. It holds the telemetry
  before faults and links, the commands before links, the true state at
  50 Hz, the mission file, its digest, the seed, the declared links and
  faults, and the commit of the program. `doc/mission-record.md`
  describes it.
- **How it is written:** the vehicles and the core put their messages in
  a queue, and one thread writes the file. The core does it after the
  measured part of the frame. Without a recorder, which is the default,
  nothing is kept.
- **True state:** the virtual agents give their own state. For ArduPilot,
  the adapter reads `SIM_STATE` from its simulator. The true state never
  goes to the twin.
- **Fly once, judge many times:** links and faults can be applied to a
  finished record. The same code decides the fate of each message in a
  run and afterwards, so both give the same messages.
- **Between two true states**, 20 ms apart, each vehicle moves in a
  straight line at constant speed. The judge solves for the instants at
  which a condition starts and stops holding. It does not test a grid of
  instants.
- **Every violation counts, however short.** The judge keeps its duration
  and the experiments report the short ones apart. The twin works in
  frames of 125 ms and calls an objective violated only when it fails
  during a whole frame, so it can never confirm a shorter violation.
- **The depth of each violation is kept too** (added with ADR 0010). With
  duration and depth, the experiments can tell a violation that the twin
  could not confirm from one that it missed because messages were lost.
- **What the record does not settle has no verdict:** a record that ends
  early, more than 0.1 s without a true state, or a signal without a
  true value.

## Alternatives considered

- Compressed text for the record: simple, but a cut file is harder to
  use, and the planned viewer reads MCAP.
- To record the telemetry after the links: each file would serve one
  condition only, and comparing methods on the same flight would need
  many flights.
- To judge the samples only: a corner cut between two samples, up to
  24 cm of path for a quadcopter at 12 m/s, would be called correct.
- To count the short violations with the others: they would look like
  failures of the twin under loss, although their cause is the frame.
- To drop the short violations: it would hide data.
- A shorter step for the true state: larger records and more load for a
  small gain. With an acceleration of 5 m/s², the real curve leaves the
  straight line by 0.25 mm in 20 ms.

## Consequences

- Records need the `mcap` package: `pip install -e ".[record]"`, also
  part of `dev`. The core and the vehicles run without it.
- The telemetry of a virtual agent is about 5% longer. X0 runs after this
  package, and the bytes of its messages are not those of the baseline.
- A violation of 125 ms or more may still not cover a whole frame. Only
  from 250 ms on does it always cover one.
- `SIM_STATE` has no time of its own, so its arrival stands for it. The
  reading was tested with a stand-in for the autopilot. The load test with
  the simulator comes in the next package and must check it.
- ArduPilot gives no true value for the battery. An objective on it is
  judged with virtual agents only.
- Commands are recorded but cannot be replayed under other links: they
  already moved the vehicles.
- Left for the full package: replay in real time for the viewer, and the
  debriefing.
