# 0014. Flights of experiment X1b

- Status: Accepted
- Date: 2026-12-30
- Package: X1b (flights, for Paper 2)

## Context

X1 has three limits that its results declare: the quadcopters lean 45
degrees, more than commercial ones do; there is no gust that lasts; and
the wind does not push the boats. It also flies over a plane without land
or water. X1b repeats it in a more realistic environment, before Paper 2,
and both are reported side by side.

## Decision

- **The place has land, water and an island,** circular or irregular, and
  the flights come in pairs that differ only in this. Circles give the three
  groups the same conditions and are easy to repeat; irregular shores show
  that the results do not need a circle. A real map of the Guaíba waits for
  the physical tests: the best stretch depends on the vehicles, on the
  permission to fly and on the depth, which are not known yet.
- **The environment follows the vehicle.** Wind and current depend on what
  is below its true position and on the time. ArduPilot takes a new wind or
  current in flight within about 15 ms, so the program that flies the
  vehicle changes the parameters of its simulator.
- **The wind on a boat is added to the current** as 3% to 5% of its speed.
  The simulated boat did not move in a wind of 12 m/s. A field study found
  about 4% for an open skiff of 4 m (Norwegian Meteorological Institute,
  report 17/2010).
- **Real pairs of mean wind and gust,** by time of the day. Drawing the two
  apart could join a calm hour with a strong gust that never came with it.
- **Quadcopters lean 30 degrees at most,** and fly at up to 10 m/s through
  the air. The speed of the detours follows the wind of the flight.
- **A plan is checked before it is flown,** with three answers: feasible,
  depends, infeasible as planned. The check speaks of the plan and is kept
  apart from the verdicts.
- **The guarantee uses the worst limit among the areas.** A vehicle that is
  silent may be over land or over water, and a limit that depends on where
  it probably is could confirm something false. Limits for each area need a
  proof of their own; they can be tried later on the same records.
- **Forbidden areas are objectives** (`stay_outside`), known before the
  flight. A list says what each one forbids, with room for a start and an
  end, which are not used yet.
- **A bridge block** flies the mission of X1 with the new vehicles and
  weather. Without it, a different result could come from the place or from
  the rest, and nobody could tell.
- **Alerts are kept from now on,** in the result of each flight. Reading
  them waits for the viewer.
- **The campaign writes only on the disk chosen,** with the flights in the
  air in memory. In X1 the logs of the simulators alone took some megabytes
  for each vehicle and minute on the system disk, and nobody used them.

## Consequences

- Each flight has its own mission file, kept in its record.
- The route check leaves out part of the windy hours. The report counts
  the draws that were refused, and the text must say so.
- The programs of X1 changed only to let X1b use them; its flights are not
  affected, because they were flown before.
- Records from now on also hold the true roll and pitch. Older records can
  still be read.

## Alternatives considered

- **Only a real map:** at least three stretches would be needed to say
  anything beyond one place, and form, size and wind would be mixed.
- **Missions of eight minutes,** so that a boat goes all the way around the
  island: with three groups each one needs only a third of the way.
- **900 flights:** about 28 hours. With 480 flights and no error, the main
  block bounds the share of flights with an error at 0.62%.
- **Wind on the boats left out again:** simpler, but it keeps a limitation
  of X1 that can be removed.
