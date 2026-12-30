# Mission declaration

A mission declaration says which vehicles take part, what their limits
are and what the mission asks of them, by order of priority (ADR 0008).
It is a TOML file. Two examples are in `configs/missions/`:

- `river-survey.toml`: 2 boats and 2 quadcopters, with one objective of
  almost every type;
- `three-groups.toml`: 15 vehicles in 3 groups of 5.

Check a file and see its objectives and weights:

```bash
python -m mission_dt.mission configs/missions/river-survey.toml
```

The exit status is 0 when the mission is ready, 1 when some objective
can never be confirmed or contradicts another one, and 2 when the file is
invalid.

The mission core does not read this file yet. The monitor of package P5
will use it.

## Mission

`schema = 1` comes first, before any table.

| Field of `[mission]` | Meaning |
| --- | --- |
| `id` | name of the mission |
| `description` | free text, optional |
| `duration_s` | duration; every window lies between 0 and this value |
| `origin_deg` | latitude and longitude of the origin |
| `telemetry_period_s` | time between two reports of a vehicle |

Positions are metres east and north of the origin. Altitudes are metres
above one reference for the whole mission.

## Vehicles, limits and groups

Each `[vehicle_classes.<name>]` declares the limits of a kind of vehicle.
They are limits with slack, not typical values: the verdicts of the twin
are guaranteed only while the vehicle respects them.

| Field | Meaning |
| --- | --- |
| `domain` | `surface` or `aerial` |
| `position_error_m` | largest horizontal error of a report |
| `speed_mps` | largest own horizontal speed |
| `drift_mps` | largest drift by wind or current |
| `altitude_error_m`, `vertical_rate_mps` | the same for the altitude; optional for surface vehicles, which stay at altitude 0 |
| `velocity_error_mps`, `acceleration_mps2` | for vehicles that report their velocity: its largest error and the largest acceleration, gusts included; both or none |
| `clock_error_s` | largest error of the time in a report, 0 by default |
| `signals.<name>` | `error` and `rate_per_s` of a signal, such as the battery |

Each `[[vehicles]]` has an `id` and a `class`. Each `[groups.<name>]`
lists its `vehicles` and may name a `leader`. A vehicle belongs to one
group at most.

## Regions

`[regions.<name>]` is a polygon or a corridor. Points are pairs of metres
east and north (`_m`) or pairs of latitude and longitude (`_deg`), in
order. The border belongs to the region.

| Shape | Fields |
| --- | --- |
| Polygon | `vertices_m` or `vertices_deg`: the corners along the border. Any shape is allowed, as long as the border does not cross or touch itself |
| Corridor | `path_m` or `path_deg`: the points of a path; `width_m`: the full width. The path may cross itself or come back over the same way |

A corridor is the way to declare a configured route. A `stay_inside` in
it asks the vehicle to follow the route. If the order or the time of the
points matters, add one `reach` for each point.

## Objectives

Each `[objectives.<name>]` has a `type`, a `scope` and, if useful, a
`description`. The scope says which vehicles it concerns:

| `scope` | Vehicles |
| --- | --- |
| `mission` | all of them |
| `group` | those of `group = "<name>"` |
| `vehicle` | the one of `vehicle = "<id>"` |

With `mission` and `group`, `domain = "surface"` or `"aerial"` keeps only
the vehicles of that domain.

| `type` | Asks for | Fields |
| --- | --- | --- |
| `stay_inside` | every vehicle inside a region, all the time | `region`, `at_least`, `tolerance_s` |
| `stay_outside` | no vehicle inside a region, such as a forbidden area | `region`, `tolerance_s` |
| `keep_apart` | every pair at least this far apart | `distance_m`, `pairs` |
| `stay_close` | every pair at most this far apart | `distance_m`, `pairs`, `tolerance_s` |
| `formation` | every pair within a band of distances, except during declared maneuvers | `min_distance_m`, `max_distance_m`, `pairs`, `maneuvers_s`, `tolerance_s` |
| `keep_between` | the altitude or a signal within limits | `quantity`, `min`, `max` (one or both) |
| `reach` | every vehicle inside a region at some time | `region`, `not_before_s`, `deadline_s`, `together`, `at_least` |
| `respond` | when a signal passes a limit, be in a region within a time | `quantity`, `below` or `above`, `region`, `within_s`, `rules` |

- Distances between vehicles include the altitude.
- `pairs = "all"` is the default; `"leader"` takes only the pairs of the
  leader with each vehicle.
- `at_least = 2` asks for two vehicles or more, instead of all, at the
  same instant.
- `reach` lets each vehicle arrive in its own time. With
  `together = true` they must be there at the same instant.
- `windows_s = [[0, 60], [90, 120]]` limits an objective to these
  intervals, in seconds from the start. Without it, the window is the
  whole mission. `deadline_s = 240` is short for `windows_s = [[0, 240]]`.
- `not_before_s = 60` makes an early arrival a violation: no vehicle
  concerned may be in the region before that time. It goes with
  `deadline_s` or with the end of the mission, not with `windows_s`.
- `maneuvers_s` lists the declared maneuvers in the same way as the
  windows. A maneuver suspends the formation only.

### Short departures

`tolerance_s = 30` allows a vehicle to leave its route or its formation
for a short time, to avoid something, to correct its course or to
overtake. Whenever the condition fails, it must hold again within that
time. A vehicle that stays out longer violates the objective, whatever
the reason and the direction in which it moves.

- Each vehicle, or each pair, has a tolerance of its own. With
  `at_least`, the tolerance is of the count.
- Without `tolerance_s`, any departure is a violation.
- The tolerance also runs after the end of the window: a departure in the
  last seconds of the mission may stay without a verdict.
- `keep_apart` takes no tolerance and no maneuver suspends it. Use it for
  the minimum distance for safety.

### Rules after an event

A `respond` sends the vehicle to `region`, such as the base. `rules`
change the place for vehicles that had already reached some other place
when the signal passed the limit:

```toml
[objectives.low-battery]
type = "respond"
scope = "mission"
quantity = "battery"
below = 14.0
region = "base"             # the default
within_s = 120

[[objectives.low-battery.rules]]
after = "point_x"           # had already been here
region = "point_y"          # so go there instead
within_s = 150              # optional; the time above by default
```

- The first rule whose `after` was reached decides. Without one, the
  default applies. Put the farthest place of a route first.
- What counts is the first time that the signal passes the limit in the
  mission. Reaching the place later, or a better reading of the signal,
  does not change the rule.

## Priorities and weights

Each `[[levels]]` has a `name` and a `ranking` of objectives, from the
most to the least important. The first level is the highest. No result in
a lower level makes up for a loss in a higher one. Every objective is in
exactly one level.

Weights compare the objectives of one level and add up to 1 in it. They
never change a verdict. There are two ways to give them:

- `importance` says, for each neighbour in the ranking, how much more the
  first one matters: `equal`, `slightly`, `clearly` or `much`. For three
  objectives it has two answers. Without the field, every answer is
  `slightly`.
- `weights` gives the numbers, largest first. They are scaled to add up
  to 1.

| `importance` | Weights |
| --- | --- |
| `slightly`, `slightly` | 52%, 30%, 17% |
| `much`, `slightly` | 66%, 21%, 13% |
| `equal`, `equal` | 33%, 33%, 33% |

## Check before the mission

The twin confirms an objective only when every position that a vehicle
may have satisfies it. So an objective with little room may be met by the
vehicles and still never be confirmed. The check compares the room with
what the declared limits need:

| Message | Meaning | What to do |
| --- | --- | --- |
| `CONTRADICTION` | two objectives put limits on the same pair that no position satisfies | change one of them |
| `NEVER SURE` | not even a report taken in the middle of the frame is enough | give more room, or a better sensor |
| `NOT GUARANTEED` | with normal telemetry the verdict may be unknown at times, even at the best place | accept it, or give more room |

The room is the distance from the best point of a region to its border,
or half the width of a corridor or of a band. For an objective that must
hold all the time in a polygon, the check also warns when less than half
of the area leaves enough room, as in a narrow strip with a wide corner.

With normal telemetry and the limits of the examples, a corridor needs
about 14 m of width for a boat and 21 m for a quadcopter.

The check looks at one vehicle or one pair at a time. It does not see
that a region is too small for the distances asked inside it, or that a
wide region has a short narrow passage.
