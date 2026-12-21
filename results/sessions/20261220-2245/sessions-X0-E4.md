# X0-E4 over 10 sessions: CPU and peak memory of the core process (E4 of Paper 1)

Each value is one session's median of its included trials. The half-width is that of the 99% prediction interval for one new session (the regression check of ADR 0004 uses the larger of it and the floor).

## Sessions

| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok | Failed | Limit failures |
|---|---|---|---|---|---|---|---|
| 20261221T023147Z | 2026-12-21T02:31:47+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T032952Z | 2026-12-21T03:29:52+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T042753Z | 2026-12-21T04:27:53+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T052558Z | 2026-12-21T05:25:58+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T062358Z | 2026-12-21T06:23:58+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T072159Z | 2026-12-21T07:21:59+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T082001Z | 2026-12-21T08:20:01+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T091802Z | 2026-12-21T09:18:02+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T101604Z | 2026-12-21T10:16:04+00:00 | 5275d94 | no | no | 20 | 0 | 0 |
| 20261221T111407Z | 2026-12-21T11:14:07+00:00 | 5275d94 | no | no | 20 | 0 | 0 |

## Metrics

| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max | Half-width | Floor |
|---|---|---|---|---|---|---|---|---|---|---|
| n_agents=0 | core | cpu_pct (%) | 10 | 0.02664 | 0.01404 | 52.7% | 0 | 0.0333 | 0.04785 | 1 |
| n_agents=0 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=0 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=0 | core | peak_rss_mib (MiB) | 10 | 22.35 | 0.01541 | 0.1% | 22.34 | 22.39 | 0.05251 | 1 |
| n_agents=100 | core | cpu_pct (%) | 10 | 10.35 | 0.07059 | 0.7% | 10.27 | 10.47 | 0.2406 | 1 |
| n_agents=100 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=100 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=100 | core | peak_rss_mib (MiB) | 10 | 24.92 | 0.0319 | 0.1% | 24.89 | 24.98 | 0.1087 | 1 |
| n_agents=10 | core | cpu_pct (%) | 10 | 1.003 | 0.01054 | 1.1% | 1 | 1.033 | 0.03591 | 1 |
| n_agents=10 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=10 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=10 | core | peak_rss_mib (MiB) | 10 | 23.2 | 0.03044 | 0.1% | 23.18 | 23.26 | 0.1038 | 1 |
| n_agents=50 | core | cpu_pct (%) | 10 | 4.687 | 0.06125 | 1.3% | 4.567 | 4.767 | 0.2088 | 1 |
| n_agents=50 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=50 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=50 | core | peak_rss_mib (MiB) | 10 | 23.94 | 0.03071 | 0.1% | 23.89 | 24 | 0.1047 | 1 |
