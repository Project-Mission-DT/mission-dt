# 0011. Flights of experiment X1

- Status: Accepted
- Date: 2026-12-26
- Package: X1 (flights, for Paper 2)

## Context

X1 compares the verdicts of the twin with what really happened. It needs
flights in which each type of objective is violated in several ways, and
others in which nothing is chosen by hand. The computer flies five missions
at a time, so the flights take about a day, and a power
failure must not lose them.

The routes of ADR 0010 are closed lists of points at one altitude. They
cannot say when something happens.

## Decision

- **Tracks:** a vehicle may follow a track, which gives its place at each
  time (`mission_dt.sitl.plan`). A quadcopter gets the place and the
  velocity four times a second. ArduRover takes a place or a velocity, so
  a boat gets a velocity that also corrects its place.
- **The simulated quadcopters may lean 45 degrees** (the default is 30).
  With 30 they fly at most about 10 m/s through the air. In a rehearsal
  with a wind of 5.5 m/s, a planned violation lasted less than a second,
  because the quadcopter fell far behind its track. With 45 they reach
  about 15 m/s, near what the wind and the tracks can ask. The planned
  detours are also slower (7 m/s instead of 8), and a vehicle that is
  still busy arrives later instead of flying faster.
- **The battery is declared** by the track, and it is both reported and
  true. The simulators have no true value for it.
- **One mission for all flights,** with every type of objective in each
  group, so any violation can fall on any group.
- **Two blocks:** one with 18 kinds of violation, the same number of each,
  and one in which the vehicles wander. They are reported apart.
- **The judge decides what happened,** in both blocks. A planned violation
  counts only if the true state shows it.
- **One master seed,** drawn after the plan is frozen. The seed of a flight
  is a hash of the master seed and the name of the flight.
- **Sessions and a journal:** every finished flight is written to the disk
  at once. After a stop, the same command goes on from there. A campaign
  refuses to go on when its code changed.
- **The calibration flights come first.** Each flight is compared with the
  limits that the mission declares. If a calibration flight goes past one,
  the evaluation does not start.
- **Python's collector of cyclic garbage is off during a flight.** It
  stops every thread of the program at once, longer and longer as the
  lists of the mission grow. In a rehearsal with six missions side by
  side, every flight lost the true state for more than 100 ms. The core is
  not changed: only the program that flies simulated missions does this.
  The collector returns after the recording ends, because it then stops
  the program for about 300 ms.
- **The records leave WSL after each session,** checked by their SHA-256.

## Alternatives considered

- The missions and waypoints of the autopilot itself: the time of each
  point would depend on the wind, and the planned violations would move.
- The experiment runner of ADR 0004: it repeats trials that are compared
  with each other. Here a flight is raw material, and five of them share
  one round.
- Less wind, for the quadcopters to keep up with 30 degrees: about 1.5 m/s
  would be the limit for nine in ten planned flights.
- One session of 24 hours: a problem of WSL would spoil all that follows.
- To repeat a flight in which a planned violation did not happen: the
  flights would then be chosen by their result.

## Consequences

- The flights can be judged by any method and under any loss later.
- The positions reported by the simulators are much better than those of a
  real receiver. The condition with realistic errors adds them to the
  record.
- The vehicles follow the plan within a few metres, so a crossing planned
  at 4 m may happen at 5 m. Against the strongest winds a quadcopter may
  fall further behind for some seconds. The depth and the times of each
  violation are measured.
- The flights with the independent models of the quadcopter are a campaign
  of their own.
- In CI, a small autopilot stands for ArduPilot, and the planned tracks
  are judged as if they were followed exactly.
