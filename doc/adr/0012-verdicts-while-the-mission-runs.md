# 0012. Verdicts while the mission runs

- Status: Accepted
- Date: 2026-12-27
- Package: P5a (verdicts and methods of comparison, for Paper 2)

## Context

A mission declares its objectives (ADR 0008), and a record says what
really happened (ADR 0009). The twin has to say, during the mission, what
it knows about each objective from the telemetry that arrived. Messages
get lost, arrive late or come out of order. An answer must never be wrong
because of that; when the telemetry does not settle it, the answer is
"unknown", with the reason.

Paper 2 needs this for experiment X1, which judges the same flights by the
twin and by simpler methods.

## Decision

- **Where:** a new subpackage, `mission_dt/monitor/`. It has no clock and
  no network: the caller gives the time and the reports. The core does not
  import it yet.
- **Three values:** holds, violated, unknown. They are combined by
  Kleene's rules.
- **Where a vehicle can be:** each report gives a disc from the largest
  speed and, with a declared acceleration, one from the velocity. The last
  report before a moment and the first one after it are used. Instead of
  the exact overlap, a few discs are kept, all of which contain the
  vehicle, plus the smallest disc around the overlap of two. Altitude and
  signals are intervals. A larger set can only give more "unknown".
- **Cells:** time is divided into frames of 125 ms, cut where a window
  starts or ends. A definite verdict of a cell is never withdrawn. A cell
  that stays unknown is judged again when a report changes what is known
  about it.
- **Instants of measurement** are judged too, inside the unknown cells. A
  short violation can then be confirmed.
- **Several cells at once:** the sets also hold for the near future, so a
  condition that is far from its limit is judged for up to 64 cells
  (8 s) together. The verdicts are the same and the cost is much lower.
- **Deadlines lost beforehand:** when a vehicle can no longer arrive in
  time, the objective is violated before its deadline.
- **Three readings:** now, so far, and the whole mission. For a condition
  with a deadline or a tolerance, "now" is about the instants whose time
  to answer ends now.
- **Reasons for "unknown":** alarm, no data, old data, near the limit. A
  test decides between the last two: would a fresh report from the same
  place settle the question?
- **Envelope alarm:** two reports of the last minute that no motion within
  the limits explains show that an assumption failed. While it stands, the
  verdicts about that vehicle are unknown, and those of the minute before
  are marked. Tests in constant time tell almost always that no pair can
  clash; otherwise every pair is compared.
- **Priorities:** each level has a verdict and a range for its score. Two
  versions of a mission are compared for every value of the unknown
  verdicts and every weight vector that respects the ranking.
- **Methods of comparison:** the last report, dead reckoning, and the rule
  of complete data, which answers only while no message is missing. They
  use the same formulas and cells, and differ only in what a report says
  about the time after it.
- **X1:** `experiments/x1/evaluate.py` judges every flight under the 13
  conditions of the plan, and again with a position error of 0.5 m under
  the nine conditions of the link. The error of a real receiver loses its
  memory in 60 s, the value of a simulator of drones. Published times go
  from seconds to minutes, so this condition is repeated with 15 s and
  with 1,259 s (21 minutes). These 11 conditions were added after the plan
  was frozen and before any result was seen, and the statistical tests of
  the plan leave the two repetitions out.

## Alternatives considered

- The exact overlap of the discs: slower, for a small gain.
- To judge the end of each frame only: a vehicle that leaves and returns
  between two frames would be called correct.
- To keep every verdict open to change: the operator could see
  "violated" become "satisfied".
- To warn as soon as a vehicle leaves its path: an allowed short departure
  would look like a violation.
- NumPy for the many comparisons: one more dependency at run time. The
  tests in constant time made it unnecessary.
- A separate and simpler program for the other methods: differences could
  then come from the program and not from the method.

## Consequences

- The guarantee holds only while the vehicles respect the declared
  limits. X1 checks this in every flight, and breaks it on purpose in two
  conditions.
- With a position error of 3 m for each vehicle, a minimum distance of
  10 m can hardly be called violated for sure, even with complete
  telemetry. The answer is "unknown, near the limit". The check before the
  mission (ADR 0008) only tells whether an objective can be confirmed as
  met, so it does not warn about this yet.
- The limits of the altitude of the boats are missing in the mission file
  of X1. The evaluation declares 0.5 m and 0.5 m/s, provisionally.
- The tests fly random missions within the limits and compare every
  verdict with the truth and with the definitions computed from scratch.
- The confidence of an unknown verdict is in ADR 0013. The joint
  evaluation of conditions comes in a package of its own.
- In the live system, the monitor will run after the frame, as an option.
  Its cost is measured in experiment X2.
