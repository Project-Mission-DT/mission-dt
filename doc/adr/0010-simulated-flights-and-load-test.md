# 0010. Simulated flights with ArduPilot and load test

- Status: Accepted
- Date: 2026-12-25
- Package: P4 (second part, for Paper 2)

## Context

Experiment X1 needs many flights of 15 vehicles, 6 boats and 9
quadcopters in three groups, each with its own ArduPilot simulator. The
code could start a few simulated boats (E6) and no quadcopter. It was not
known how many simulators one computer runs in real time. A simulator
that falls behind changes the flight without any message.

The wind and the water current of the simulators are planned for the
random conditions of X1. Reading the source is not enough to know that
they act on the vehicles.

## Decision

- **One version of ArduPilot:** 4.7.1 for boats and quadcopters, built
  from source by `scripts/setup_ardupilot.sh`, which checks the commit.
- **Frames:** boats use `motorboat`, the frame whose simulator has a water
  current, and quadcopters use `quad`.
- **A Python environment apart** builds and runs the simulated flights.
  The environment of the timing sessions keeps its frozen packages (ADR
  0005).
- **The vehicles fly their own routes.** The autopilot goes from point to
  point of a routes file (`configs/flights/`). The core receives the
  telemetry and sends commands, and the vehicles only measure the delay of
  the commands. The flight does not depend on losses, so a loss can be
  applied to its record afterwards (ADR 0009).
- **One process per mission,** with its own broker on its own loopback
  address, its core, its adapters and its recorder. Missions that run side
  by side share nothing but the computer. This works on Linux only.
- **Load test with limits set in advance**
  (`experiments/specs/load-test.toml`): real-time factor of at least 0.99,
  no gap above 0.1 s in the true state, every objective settled by the
  judge, and no late frame. The number of missions for X1 is at most the
  largest level that passes, with every smaller one passing too.
- **Every flight reports the same measures,** so a flight in which the
  computer fell behind is found and flown again.
- **Model check** (`experiments/specs/model-check.toml`): a boat with its
  motor stopped must drift with the current, and a quadcopter in hover
  must lean against the wind and hold its position. Wind and current enter
  X1 only if it passes.

## Alternatives considered

- The packages of the simulators distributed by ArduPilot: quicker to
  install, but the version changes with time.
- Frame `rover` for the boats: its simulator has no water current.
- The core moves the vehicles, as in E6: a loss would change the flight,
  and each condition would need flights of its own.
- One process for all missions: Python runs one thread at a time, and the
  missions would delay each other.
- Faster than real time: the core works with the clock of the computer.

## Consequences

- X1 can start its flights with `mission_dt.sitl.flight`.
- The true state has no time of its own, so its arrival stands for it.
  The load test measures this error (`late_p99_ms`): 10 ms are 0.1 m for
  a vehicle at 10 m/s.
- The routes of X1, with their violations on purpose, are still to be
  written.
- The boat of the simulator has no sideways drag in the water, the wind
  does not push it, and waves only tilt it.
- In CI, a small autopilot written for the tests stands for ArduPilot.
