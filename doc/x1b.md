# Experiment X1b: the flights of X1 in a more realistic environment

X1 flew over an empty plane, with a constant wind, no gusts that last, no
wind on the boats and quadcopters that lean 45 degrees. X1b flies 700
missions of five minutes with land, water, an island, forbidden areas,
real wind and quadcopters that lean 30 degrees at most (ADR 0014). The
vehicles, the groups and the objectives are those of X1, so the results of
the two can be put side by side.

As in X1, the losses and outages are applied later to the records: they are
not types of flight.

## The place

Land, water and an island, one inside the other, shared by three groups of
five vehicles. Each group goes around the island in its own sector of 120
degrees: the boats in the water, two quadcopters near the shore and one
over the land.

| Measure | Range, drawn for each pair of flights |
| --- | --- |
| Radius of the land | 300 to 400 m |
| Radius of the water | 140 to 200 m |
| Radius of the island | 35 to 60 m |
| Narrowest water, narrowest land | 100 m and 110 m; in an irregular place, 95 m and 100 m in every direction |
| Irregular shore | four waves (2 to 5 around the place) that change the radius by up to 10% to 22%, less when a band would be too narrow |
| Forbidden area for flight | none, or a circle with a radius of 25 to 40 m |
| Forbidden area for navigation | none, or a circle with a radius of 10 to 20 m |

Flights come in **pairs**: a circular place and an irregular one, with the
same radii, wind, time of the day, forbidden areas and behaviour. The
shores are smooth: there are no narrow channels and no arms of a river.
Every area of water is taken as deep enough for the boats.

The routes are planned around the forbidden areas, which are known before
the flight. The vehicles do not find them by themselves. Water near the
shore counts as water: the surface changes at the line, with no band
between the two.

## The weather

- **Mean wind and strongest gust** come together from one real hour of the
  station of INMET at Belém Novo, Porto Alegre: 27,961 hours, December
  2022 to November 2026 (`experiments/x1b/wind.csv`). Hours with a gust
  above 10 m/s are left out.
- **Time of the day:** morning (7 to 11 h), afternoon (12 to 18 h) or night
  (19 to 6 h). The mean wind over water is 1.1, 1.2 or 1.45 times the one
  over land. The gusts are the same over both.
- **Gusts** rise in 1.5 to 3 s, stay 3 to 8 s and fall in 2 to 4 s, with 10
  to 40 s between them. One reaches the strongest gust of the hour.
- **Water current:** 0 to 0.5 m/s, from any direction. There are no hourly
  records of it, so it does not depend on the time of the day.
- **Wind on the boats:** the simulated boat does not feel the wind, so 3%
  to 5% of its speed is added to the current. Search and rescue calls this
  *leeway*.

The program that flies a vehicle looks up the wind and the current at its
true position four times a second and changes them in its simulator.

## The flights

| Block | Flights | Content |
| --- | --- | --- |
| Calibration | 100 | same mixture as the main block; never used in the evaluation |
| Main | 480 | 24 types with 20 flights each |
| Bridge | 80 | the mission of X1 with the vehicles and the weather of X1b, to separate the effect of the place from the others |
| Near the limit | 40 | the wind is changed until the plan is near what a quadcopter can do, to test the route check |

The 24 types cross the place (circular, irregular), the time of the day
(three), the forbidden areas (none, or one to three) and the behaviour
(planned, random). Four in five planned flights have one violation in each
group. There are 20 kinds: the 18 of X1 (`doc/x1.md`) and two new ones, a
quadcopter and a boat that go into a forbidden area.

## The route check

Before a flight, a program compares the speed that each vehicle needs
through the air or the water with the one that it can keep: 10 m/s for a
quadcopter that leans 30 degrees and 2 m/s for a boat.

| Answer | Meaning |
| --- | --- |
| feasible | it keeps up even in the strongest gust |
| depends | only in the gusts it may fall behind |
| infeasible as planned | it cannot keep up in the mean wind for 3 s or more |

Outside the block near the limit, a plan that is infeasible is drawn again,
with other weather if needed. **This leaves out part of the windy hours,**
so the report counts every draw that was refused, and why. A plan is also
drawn again when a boat would come within 6 m of land, or when a planned
flight would break something that was not asked for.

`mission_dt.mission.reach` also refuses a mission that would leave less than
20% of the battery. The simulators have no realistic battery, so X1b does
not test this rule.

## What is kept of each flight

The record (`doc/mission-record.md`) is enough to draw the place and the
routes again, and to go over any stretch of the mission:

| Content | Where |
| --- | --- |
| Position, altitude, velocity, roll, pitch, yaw and battery, 8 times a second, as reported | telemetry |
| The same, 50 times a second, as they really were | true state |
| Wind, current and surface under each vehicle, at each change | events `environment` |
| Planned route of each vehicle | attachment `tracks.toml` |
| Every measure of the place, the forbidden areas, the weather, the gusts and the answer of the route check | attachment `scenario.json` |
| Regions and objectives | attachment `mission.toml` |

The result of the flight also holds its **alerts**: for each violation, the
objective and its level, the vehicles and groups, the start and the end,
and where each vehicle was at both moments. They come from the true state.
Those of the twin are made later, from the messages that arrive.

## Run it on Windows

Prepare WSL2 once with `scripts/setup_ardupilot.sh`. Close every WSL window
and other programs. In PowerShell, in the Windows copy of the repository:

```powershell
# rehearsal: two sessions of five flights, about 16 minutes
powershell -ExecutionPolicy Bypass -File scripts\run_x1b.ps1 -Rehearsal

# the campaign: fourteen sessions of 50 flights, about 22 hours
powershell -ExecutionPolicy Bypass -File scripts\run_x1b.ps1 -Seed "<master seed>" -AutoStart
```

Everything is written in `D:\Temp\mission-dt-x1b-main` (`-Folder` changes
it): 31 MB for each flight, about 21 GB in all. The flights in the air are
kept in memory, and the simulators write no log.

**After a power failure,** sign in to Windows. With `-AutoStart`, the
campaign goes on by itself after one minute; without it, give the last
command again, with or without the seed. Only the flights that were in the
air are flown again. `-RemoveAutoStart` removes the automatic start, which
also goes away when every flight was flown.

**The code must not change** while the campaign is not finished: do not
update the WSL copy of the repository.

What the campaign does by itself when the computer falls behind, a flight
fails or a limit is passed is the same as in X1 (`doc/x1.md`). The master
seed is drawn after the plan is frozen, in the same way.
