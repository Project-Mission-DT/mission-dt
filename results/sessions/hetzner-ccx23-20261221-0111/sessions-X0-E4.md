# X0-E4 over 10 sessions: CPU and peak memory of the core process (E4 of Paper 1)

Each value is one session's median of its included trials. The half-width is that of the 99% prediction interval for one new session (the regression check of ADR 0004 uses the larger of it and the floor).

## Sessions

| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok | Failed | Limit failures |
|---|---|---|---|---|---|---|---|
| 20261221T015734Z | 2026-12-21T01:57:34+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T025504Z | 2026-12-21T02:55:04+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T035240Z | 2026-12-21T03:52:40+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T045010Z | 2026-12-21T04:50:10+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T054746Z | 2026-12-21T05:47:46+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T064519Z | 2026-12-21T06:45:19+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T074250Z | 2026-12-21T07:42:50+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T084029Z | 2026-12-21T08:40:29+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T093800Z | 2026-12-21T09:38:00+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T103531Z | 2026-12-21T10:35:31+00:00 | 5275d94 | no | no | 20 | 0 | 0 |

## Metrics

| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max | Half-width | Floor |
|---|---|---|---|---|---|---|---|---|---|---|
| n_agents=0 | core | cpu_pct (%) | 10 | 0.05993 | 0.01404 | 23.4% | 0.0333 | 0.0666 | 0.04785 | 1 |
| n_agents=0 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=0 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=0 | core | peak_rss_mib (MiB) | 10 | 22.29 | 0.02154 | 0.1% | 22.27 | 22.34 | 0.07341 | 1 |
| n_agents=100 | core | cpu_pct (%) | 10 | 8.816 | 0.6271 | 7.1% | 8.233 | 10.37 | 2.138 | 1 |
| n_agents=100 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=100 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=100 | core | peak_rss_mib (MiB) | 10 | 24.82 | 0.05451 | 0.2% | 24.76 | 24.95 | 0.1858 | 1 |
| n_agents=10 | core | cpu_pct (%) | 10 | 1.143 | 0.1296 | 11.3% | 0.9666 | 1.433 | 0.4417 | 1 |
| n_agents=10 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=10 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=10 | core | peak_rss_mib (MiB) | 10 | 23.13 | 0.02661 | 0.1% | 23.07 | 23.16 | 0.09069 | 1 |
| n_agents=50 | core | cpu_pct (%) | 10 | 4.283 | 0.2965 | 6.9% | 4 | 4.966 | 1.011 | 1 |
| n_agents=50 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=50 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=50 | core | peak_rss_mib (MiB) | 10 | 23.87 | 0.0313 | 0.1% | 23.82 | 23.91 | 0.1067 | 1 |
