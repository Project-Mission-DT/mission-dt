# X0-E4 over 5 sessions: CPU and peak memory of the core process (E4 of Paper 1)

Each value is one session's median of its included trials. The half-width is that of the 99% prediction interval for one new session (the regression check of ADR 0004 uses the larger of it and the floor).

## Sessions

| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok | Failed | Limit failures |
|---|---|---|---|---|---|---|---|
| 20261220T174304Z | 2026-12-20T17:43:04+00:00 | 75388e0 | no | no | 20 | 0 | 0 |
| 20261220T184107Z | 2026-12-20T18:41:07+00:00 | 75388e0 | no | no | 20 | 0 | 0 |
| 20261220T193906Z | 2026-12-20T19:39:06+00:00 | 75388e0 | no | no | 20 | 0 | 0 |
| 20261220T203706Z | 2026-12-20T20:37:06+00:00 | 75388e0 | no | no | 20 | 0 | 0 |
| 20261220T213507Z | 2026-12-20T21:35:07+00:00 | 75388e0 | no | no | 20 | 0 | 0 |

## Metrics

| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max | Half-width | Floor |
|---|---|---|---|---|---|---|---|---|---|---|
| n_agents=0 | core | cpu_pct (%) | 5 | 0.03329 | 1.278e-06 | 0.0% | 0.03329 | 0.0333 | 6.445e-06 | 1 |
| n_agents=0 | core | frames | 5 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=0 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=0 | core | peak_rss_mib (MiB) | 5 | 22.38 | 0.02093 | 0.1% | 22.35 | 22.39 | 0.1055 | 1 |
| n_agents=100 | core | cpu_pct (%) | 5 | 10.46 | 0.07226 | 0.7% | 10.37 | 10.53 | 0.3644 | 1 |
| n_agents=100 | core | frames | 5 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=100 | core | peak_rss_mib (MiB) | 5 | 24.92 | 0.05178 | 0.2% | 24.86 | 25 | 0.2611 | 1 |
| n_agents=10 | core | cpu_pct (%) | 5 | 1.033 | 0.02357 | 2.3% | 1 | 1.067 | 0.1189 | 1 |
| n_agents=10 | core | frames | 5 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=10 | core | peak_rss_mib (MiB) | 5 | 23.18 | 0.01902 | 0.1% | 23.15 | 23.19 | 0.09591 | 1 |
| n_agents=50 | core | cpu_pct (%) | 5 | 4.773 | 0.07226 | 1.5% | 4.7 | 4.867 | 0.3644 | 1 |
| n_agents=50 | core | frames | 5 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=50 | core | peak_rss_mib (MiB) | 5 | 23.93 | 0.02889 | 0.1% | 23.89 | 23.95 | 0.1457 | 1 |
