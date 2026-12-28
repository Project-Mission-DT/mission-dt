# 0013. Confidence of unknown verdicts

- Status: Accepted
- Date: 2026-12-27
- Package: P5b (confidence, for Paper 2)

## Context

When the telemetry does not settle an objective, the monitor answers
"unknown" (ADR 0012). During an outage this can last many seconds, and the
operator needs to know whether the vehicle is probably fine. The number
must be honest: among the answers with 90%, about nine in ten should turn
out true. It must also never touch the definite verdicts, which are
proved.

## Decision

- **Only for "unknown":** a definite verdict gets no number.
- **Measured deviations:** in the calibration flights, the way of each
  vehicle after a report is compared with its course, which goes on with
  the reported velocity and altitude. A deviation has metres ahead, to the
  right and up, and the change of each signal, every 0.25 s up to 16 s.
  No shape is assumed for the errors.
- **Samples:** each measured deviation is one sample. The confidence is
  the share of the samples in which the objective is met. Samples outside
  the sets of the monitor are left out. When a later report exists, each
  sample is bent so that it ends there.
- **By class:** the deviations of boats are used for every boat, and those
  of quadcopters for every quadcopter. Vehicles of one group take theirs
  from the same moment of the same flight, so a pair is judged with what
  was measured on pairs.
- **Formulas over time:** every sample is a path, and the formula of the
  objective is judged on it, for the readings "now" and "so far". There is
  no number for the future of the mission.
- **Correction:** each calibration flight is judged with the deviations of
  the other ones. What was said and what happened teach one correction for
  each type of objective: a line on the scale of the log odds, pulled
  towards no correction when the flights are few. Every flight has the
  same weight.
- **One vehicle or one pair gives a number, several give a range.** What
  ties their errors is not known, so only the limits that always hold are
  given.
- **No number** while an alarm stands, before the first report, when the
  silence is longer than 16 s (an outage of 15 s and the messages lost
  around it), or when no sample is inside the sets.
- **X1:** the twin's number is compared, on the same unknown verdicts, with
  the number before the correction, with a uniform distribution over the
  set and with a constant for each type of objective. One more number
  knows the move that the vehicle had started before its last message; it
  shows what a message with the current move would be worth. The condition
  with a real receiver has a calibration of its own. All of this was fixed
  after the plan was frozen and before any result was seen.

## Alternatives considered

- A normal distribution fitted by age: simpler, but it assumes a shape.
- The uniform distribution as the main model: it ignores that a vehicle is
  usually near its course. It is kept as a comparison.
- Deviations by vehicle: fewer samples for each one, with no gain in the
  test flights.
- No correction: in the test flights the number was too sure of itself
  when a vehicle turned back during the silence.
- A step function as the correction: with few violations of a type it
  follows chance, and it can say 0 or 100% about something unknown.
- To multiply the chances of several vehicles: the same wind acts on all of
  them, so they are not independent.
- To use the announced move in the definite verdicts: a vehicle may not
  carry it out, for example because of a gust.
- NumPy for the samples: each sample is one bit of an integer, and "and",
  "or" and "not" act on all of them at once, so it was not needed.

## Consequences

- The number is good only in conditions like those of the calibration:
  wind, current and moves. Hardware failures are not part of it, and
  another river or fleet needs flights of its own.
- The correction needs calibration flights with violations of every type.
- The tests place the samples at the true position and check that every
  formula over time then agrees with the truth.
- The numbers of 15 vehicles in an outage take a tenth of a second, and
  those about the whole past more. The live system will compute them when
  the operator asks, or once a second, and never inside the frame.
- No message carries the current move today. In X1 it comes from the plan
  of the flight.
