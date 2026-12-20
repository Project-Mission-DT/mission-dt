# X0-E2 over 5 sessions: Separation reaction latency with N agents (E2 of Paper 1)

Each value is one session's median of its included trials. The half-width is that of the 99% prediction interval for one new session (the regression check of ADR 0004 uses the larger of it and the floor).

## Sessions

| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok | Failed | Limit failures |
|---|---|---|---|---|---|---|---|
| 20261220T172236Z | 2026-12-20T17:22:36+00:00 | 75388e0 | no | no | 15 | 0 | 0 |
| 20261220T182039Z | 2026-12-20T18:20:39+00:00 | 75388e0 | no | no | 15 | 0 | 0 |
| 20261220T191838Z | 2026-12-20T19:18:38+00:00 | 75388e0 | no | no | 15 | 0 | 0 |
| 20261220T201638Z | 2026-12-20T20:16:38+00:00 | 75388e0 | no | no | 15 | 0 | 0 |
| 20261220T211439Z | 2026-12-20T21:14:39+00:00 | 75388e0 | no | no | 15 | 0 | 0 |

## Metrics

| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max | Half-width | Floor |
|---|---|---|---|---|---|---|---|---|---|---|
| n_agents=10 | core | avoid_events | 5 | 1035 | 22.08 | 2.1% | 1016 | 1063 | 111.4 | 0 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.049 | 0.01658 | 1.6% | 1.024 | 1.068 | 0.0836 | 1 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.7039 | 0.08017 | 11.4% | 0.6207 | 0.8319 | 0.4043 | 1 |
| n_agents=10 | core | frames | 5 | 320 | 0 | 0.0% | 320 | 320 | 0 | 0 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 59.4 | 1.325 | 2.2% | 58.29 | 60.9 | 6.682 | 1 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.1 | 0.1406 | 0.1% | 118 | 118.3 | 0.7093 | 1 |
| n_agents=25 | core | avoid_events | 5 | 4142 | 96.12 | 2.3% | 4017 | 4238 | 484.8 | 0 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.38 | 0.03811 | 1.6% | 2.317 | 2.421 | 0.1922 | 1 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.431 | 0.142 | 9.9% | 1.232 | 1.591 | 0.7162 | 1 |
| n_agents=25 | core | frames | 5 | 320 | 0 | 0.0% | 320 | 320 | 0 | 0 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 60.83 | 0.6349 | 1.0% | 59.9 | 61.46 | 3.202 | 1 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.1 | 0.2181 | 0.2% | 120.9 | 121.5 | 1.1 | 1 |
| n_agents=50 | core | avoid_events | 5 | 1.351e+04 | 81.64 | 0.6% | 1.338e+04 | 1.36e+04 | 411.7 | 0 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.854 | 0.03744 | 0.8% | 4.794 | 4.888 | 0.1888 | 1 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.949 | 0.279 | 9.5% | 2.747 | 3.438 | 1.407 | 1 |
| n_agents=50 | core | frames | 5 | 320 | 0 | 0.0% | 320 | 320 | 0 | 0 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.16 | 0.2323 | 0.4% | 61.76 | 62.32 | 1.171 | 1 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 123 | 0.2447 | 0.2% | 122.6 | 123.3 | 1.234 | 1 |
