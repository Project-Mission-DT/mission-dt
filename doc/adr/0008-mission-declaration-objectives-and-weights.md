# 0008. Mission declaration, objectives and weights

- Status: Accepted
- Date: 2026-12-25
- Package: P3 (minimal version, for Paper 2)

## Context

The twin of Paper 1 knows where the vehicles are, but not what the
mission asks of them. The monitor of package P5 needs objectives with
time windows, priorities and weights, and the limits that the operator
declares for each vehicle. The formal model fixes what must be
expressed: conditions on regions, distances, altitude and signals;
objectives that hold always, at some time, or as an answer to an event;
strict priority levels, with weights only inside a level.

Paper 2 needs a small part of the full package. This record covers that
part only.

## Decision

- **Where:** a new subpackage, `mission_dt/mission/`. The mission core,
  the agents and the messages do not change and do not import it.
- **File:** one TOML file for each mission (`configs/missions/`), read
  and checked in full before use. An unknown field, a missing one or a
  reference to something undeclared is an error with its place in the
  file. `doc/mission-declaration.md` describes the fields.
- **Objectives by type:** the operator chooses one of seven types
  (`stay_inside`, `keep_apart`, `stay_close`, `formation`,
  `keep_between`, `reach`, `respond`) and a scope: the mission, a group
  or a vehicle. The reader turns each objective into one formula of the
  formal model.
- **Regions:** polygons of any shape, or corridors around a path, in
  metres from the mission's origin or in degrees. Conversion uses the constant of the core, so distances
  agree with those of the agents.
- **Short departures:** `tolerance_s` lets a vehicle leave its route or
  its formation, if it is back within that time. In the formal model it
  is an answer to an event: whenever the condition fails, it holds again
  in time. The minimum distance for safety takes no tolerance.
- **Early arrival:** `not_before_s` forbids the vehicle to be at the
  place before a time.
- **Rules after an event:** a `respond` may choose another place for the
  vehicles that had reached a given one when the signal first passed its
  limit. The choice is made at that instant and does not change later.
- **Priorities:** levels in order, each with a ranking of its
  objectives. Weights come from the ranking by the cardinal sum
  reciprocal formula, with the answers `equal`, `slightly` (default),
  `clearly` and `much`, or from numbers given by the operator. A level
  compares only with itself, and no weight changes a verdict.
- **Limits:** declared for each class of vehicle: errors, largest speed
  and drift, clock error and, for vehicles that report their velocity,
  its error and the largest acceleration.
- **Check before the mission:** `python -m mission_dt.mission <file>`
  warns when an objective leaves less room than the uncertainty that the
  limits allow, and when two distance limits contradict each other.
- **Identity:** a digest of the content of the file, without comments and
  layout, so that a recording can name the declaration it followed.

## Alternatives considered

- JSON, as the mission files of Paper 1: no comments, and a declaration
  needs them. The old files keep working for the demonstrations.
- YAML: one more dependency at run time, and silent conversions of
  values.
- SysML v2 as the file that the twin reads: it stays the planned format
  of the mission editor, which will write this declaration as well.
- Formulas written as text by the operator: more general, but easy to
  get wrong and hard to check. Code can still build any formula with
  the classes of `mission_dt/mission/objectives.py`.
- A route as a list of points only, without a width: it does not say how
  far is too far. As a polygon drawn by hand: laborious, and the check
  could not tell that a stretch is too narrow.
- A tolerance that depends on the direction in which the vehicle moves:
  the direction does not say by itself whether a maneuver is justified,
  and the time out already limits it.
- Rules that look at the place again at each instant: a vehicle that
  passes the place on its way back would receive a second order.
- Weights as numbers only: people find exact numbers hard to give. A
  ranking is enough, and the numbers stay possible.

## Consequences

- P4 can judge the conditions on the true state with `holds`, and P5
  reads the formulas, the limits and the weights from `MissionSpec`.
- X0 measures the same core as before.
- "Was in a place before an event" is a condition on the past, new in the
  formal model. Its verdict with incomplete telemetry needs a definition
  and a proof before P5 uses it.
- Left for later, each with its package: versions of a mission during
  its execution, policies for the leader and for the departure of a
  vehicle, the emergency profile, and full vehicle profiles.
- An objective that answers to an alarm of the twin waits for P5, where
  alarms exist. Today `respond` answers to the altitude or to a signal.
- The check looks at one vehicle or one pair at a time. It does not see
  that a region is too small for the distances asked inside it, or that
  a wide region has a short narrow passage.
- The conversion of degrees differs from the ellipsoid by less than 1%.
  Missions over many kilometres need another one.
