# X0-E2 over 10 sessions: Separation reaction latency with N agents (E2 of Paper 1)

Each value is one session's median of its included trials. The half-width is that of the 99% prediction interval for one new session (the regression check of ADR 0004 uses the larger of it and the floor).

## Sessions

| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok | Failed | Limit failures |
|---|---|---|---|---|---|---|---|
| 20261221T013707Z | 2026-12-21T01:37:07+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T023437Z | 2026-12-21T02:34:37+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T033213Z | 2026-12-21T03:32:13+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T042943Z | 2026-12-21T04:29:43+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T052719Z | 2026-12-21T05:27:19+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T062452Z | 2026-12-21T06:24:52+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T072223Z | 2026-12-21T07:22:23+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T082001Z | 2026-12-21T08:20:01+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T091732Z | 2026-12-21T09:17:32+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T101504Z | 2026-12-21T10:15:04+00:00 | 5275d94 | no | no | 15 | 0 | 0 |

## Metrics

| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max | Half-width | Floor |
|---|---|---|---|---|---|---|---|---|---|---|
| n_agents=10 | core | avoid_events | 10 | 1051 | 15.31 | 1.5% | 1017 | 1063 | 52.17 | 0 |
| n_agents=10 | core | core_cpu_pct (%) | 10 | 1.096 | 0.1083 | 9.9% | 0.9348 | 1.273 | 0.3692 | 1 |
| n_agents=10 | core | frame_p99_ms (ms) | 10 | 1.096 | 0.1136 | 10.4% | 0.964 | 1.258 | 0.3873 | 1 |
| n_agents=10 | core | frames | 10 | 320 | 0 | 0.0% | 320 | 320 | 0 | 0 |
| n_agents=10 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 10 | 61.11 | 1.243 | 2.0% | 58.25 | 62.22 | 4.237 | 1 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 10 | 118.6 | 0.3277 | 0.3% | 118.2 | 119.1 | 1.117 | 1 |
| n_agents=25 | core | avoid_events | 10 | 3997 | 71.84 | 1.8% | 3892 | 4119 | 244.8 | 0 |
| n_agents=25 | core | core_cpu_pct (%) | 10 | 2.101 | 0.1203 | 5.7% | 1.955 | 2.292 | 0.4102 | 1 |
| n_agents=25 | core | frame_p99_ms (ms) | 10 | 1.681 | 0.2273 | 13.5% | 1.387 | 2.072 | 0.7749 | 1 |
| n_agents=25 | core | frames | 10 | 320 | 0 | 0.0% | 320 | 320 | 0 | 0 |
| n_agents=25 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 10 | 62.08 | 0.8598 | 1.4% | 60.46 | 63.68 | 2.931 | 1 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 10 | 121.7 | 0.367 | 0.3% | 121.3 | 122.6 | 1.251 | 1 |
| n_agents=50 | core | avoid_events | 10 | 1.354e+04 | 100.2 | 0.7% | 1.335e+04 | 1.369e+04 | 341.7 | 0 |
| n_agents=50 | core | core_cpu_pct (%) | 10 | 4.26 | 0.2083 | 4.9% | 3.983 | 4.643 | 0.71 | 1 |
| n_agents=50 | core | frame_p99_ms (ms) | 10 | 8.172 | 0.7726 | 9.5% | 7.005 | 9.255 | 2.633 | 1 |
| n_agents=50 | core | frames | 10 | 320 | 0 | 0.0% | 320 | 320 | 0 | 0 |
| n_agents=50 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 10 | 62.65 | 0.2971 | 0.5% | 62.17 | 63.14 | 1.013 | 1 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 10 | 126.2 | 0.3618 | 0.3% | 125.4 | 126.7 | 1.233 | 1 |
