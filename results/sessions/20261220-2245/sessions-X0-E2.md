# X0-E2 over 10 sessions: Separation reaction latency with N agents (E2 of Paper 1)

Each value is one session's median of its included trials. The half-width is that of the 99% prediction interval for one new session (the regression check of ADR 0004 uses the larger of it and the floor).

## Sessions

| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok | Failed | Limit failures |
|---|---|---|---|---|---|---|---|
| 20261221T021119Z | 2026-12-21T02:11:19+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T030923Z | 2026-12-21T03:09:23+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T040725Z | 2026-12-21T04:07:25+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T050530Z | 2026-12-21T05:05:30+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T060330Z | 2026-12-21T06:03:30+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T070131Z | 2026-12-21T07:01:31+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T075933Z | 2026-12-21T07:59:33+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T085734Z | 2026-12-21T08:57:34+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T095535Z | 2026-12-21T09:55:35+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T105338Z | 2026-12-21T10:53:38+00:00 | 5275d94 | no | no | 15 | 0 | 0 |

## Metrics

| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max | Half-width | Floor |
|---|---|---|---|---|---|---|---|---|---|---|
| n_agents=10 | core | avoid_events | 10 | 1032 | 23.46 | 2.3% | 984 | 1062 | 79.95 | 0 |
| n_agents=10 | core | core_cpu_pct (%) | 10 | 1.034 | 0.04359 | 4.2% | 0.9856 | 1.129 | 0.1486 | 1 |
| n_agents=10 | core | frame_p99_ms (ms) | 10 | 0.7621 | 0.1207 | 15.8% | 0.6432 | 0.9981 | 0.4112 | 1 |
| n_agents=10 | core | frames | 10 | 320 | 0 | 0.0% | 320 | 320 | 0 | 0 |
| n_agents=10 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 10 | 58.46 | 0.9545 | 1.6% | 57.74 | 61.09 | 3.253 | 1 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 10 | 118 | 0.1127 | 0.1% | 117.9 | 118.3 | 0.3842 | 1 |
| n_agents=25 | core | avoid_events | 10 | 4066 | 65.1 | 1.6% | 3958 | 4166 | 221.9 | 0 |
| n_agents=25 | core | core_cpu_pct (%) | 10 | 2.338 | 0.05308 | 2.3% | 2.288 | 2.453 | 0.1809 | 1 |
| n_agents=25 | core | frame_p99_ms (ms) | 10 | 1.203 | 0.1338 | 11.1% | 0.9848 | 1.392 | 0.4561 | 1 |
| n_agents=25 | core | frames | 10 | 320 | 0 | 0.0% | 320 | 320 | 0 | 0 |
| n_agents=25 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 10 | 61.39 | 0.5179 | 0.8% | 60.51 | 62.01 | 1.765 | 1 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 10 | 121.2 | 0.1123 | 0.1% | 121.1 | 121.4 | 0.3828 | 1 |
| n_agents=50 | core | avoid_events | 10 | 1.357e+04 | 104.4 | 0.8% | 1.336e+04 | 1.371e+04 | 355.9 | 0 |
| n_agents=50 | core | core_cpu_pct (%) | 10 | 4.789 | 0.1032 | 2.2% | 4.723 | 5.067 | 0.3517 | 1 |
| n_agents=50 | core | frame_p99_ms (ms) | 10 | 2.858 | 0.3755 | 13.1% | 2.496 | 3.72 | 1.28 | 1 |
| n_agents=50 | core | frames | 10 | 320 | 0 | 0.0% | 320 | 320 | 0 | 0 |
| n_agents=50 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 10 | 62.09 | 0.2131 | 0.3% | 61.83 | 62.41 | 0.7264 | 1 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 10 | 123 | 0.1274 | 0.1% | 122.9 | 123.2 | 0.4344 | 1 |
