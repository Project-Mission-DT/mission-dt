# X0-E1 over 10 sessions: Frame compute time with N agents (E1 of Paper 1)

Each value is one session's median of its included trials. The half-width is that of the 99% prediction interval for one new session (the regression check of ADR 0004 uses the larger of it and the floor).

## Sessions

| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok | Failed | Limit failures |
|---|---|---|---|---|---|---|---|
| 20261221T014718Z | 2026-12-21T01:47:18+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T024522Z | 2026-12-21T02:45:22+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T034324Z | 2026-12-21T03:43:24+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T044129Z | 2026-12-21T04:41:29+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T053929Z | 2026-12-21T05:39:29+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T063730Z | 2026-12-21T06:37:30+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T073532Z | 2026-12-21T07:35:32+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T083333Z | 2026-12-21T08:33:33+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T093134Z | 2026-12-21T09:31:34+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T102937Z | 2026-12-21T10:29:37+00:00 | 5275d94 | no | no | 40 | 0 | 0 |

## Metrics

| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max | Half-width | Floor |
|---|---|---|---|---|---|---|---|---|---|---|
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 10 | 10.76 | 0.2934 | 2.7% | 10.04 | 11.02 | 1 | 1 |
| n_agents=100 | core | core_cpu_pct (%) | 10 | 10.12 | 0.06928 | 0.7% | 9.963 | 10.2 | 0.2361 | 1 |
| n_agents=100 | core | frame_max_ms (ms) | 10 | 18.83 | 0.653 | 3.5% | 17.82 | 19.92 | 2.226 | 1 |
| n_agents=100 | core | frame_p50_ms (ms) | 10 | 6.828 | 0.194 | 2.8% | 6.543 | 7.145 | 0.6613 | 1 |
| n_agents=100 | core | frame_p99_ms (ms) | 10 | 14.56 | 0.8554 | 5.9% | 13.39 | 16.02 | 2.915 | 1 |
| n_agents=100 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=100 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 10 | 0.4563 | 0.06986 | 15.3% | 0.3883 | 0.6269 | 0.2381 | 1 |
| n_agents=100 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 10 | 8.927 | 0.3816 | 4.3% | 8.402 | 9.442 | 1.301 | 1 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 10 | 0.9495 | 0.02299 | 2.4% | 0.9274 | 0.9956 | 0.07835 | 1 |
| n_agents=10 | core | core_cpu_pct (%) | 10 | 0.9488 | 0.008441 | 0.9% | 0.9264 | 0.9568 | 0.02877 | 1 |
| n_agents=10 | core | frame_max_ms (ms) | 10 | 0.7175 | 0.03928 | 5.5% | 0.682 | 0.7874 | 0.1339 | 1 |
| n_agents=10 | core | frame_p50_ms (ms) | 10 | 0.2396 | 0.002594 | 1.1% | 0.2335 | 0.2419 | 0.00884 | 1 |
| n_agents=10 | core | frame_p99_ms (ms) | 10 | 0.5366 | 0.01652 | 3.1% | 0.5045 | 0.5623 | 0.05632 | 1 |
| n_agents=10 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=10 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 10 | 0.2826 | 0.04466 | 15.8% | 0.2487 | 0.3714 | 0.1522 | 1 |
| n_agents=10 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 10 | 0.5725 | 0.03079 | 5.4% | 0.5224 | 0.6227 | 0.1049 | 1 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 10 | 0.3035 | 0.02157 | 7.1% | 0.2751 | 0.3331 | 0.07351 | 1 |
| n_agents=1 | core | core_cpu_pct (%) | 10 | 0.1663 | 0.0008103 | 0.5% | 0.1652 | 0.1676 | 0.002762 | 1 |
| n_agents=1 | core | frame_max_ms (ms) | 10 | 0.2314 | 0.01896 | 8.2% | 0.2034 | 0.2656 | 0.06462 | 1 |
| n_agents=1 | core | frame_p50_ms (ms) | 10 | 0.06639 | 0.0007545 | 1.1% | 0.0654 | 0.06788 | 0.002572 | 1 |
| n_agents=1 | core | frame_p99_ms (ms) | 10 | 0.1904 | 0.003857 | 2.0% | 0.1849 | 0.1969 | 0.01315 | 1 |
| n_agents=1 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=1 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 10 | 0.2744 | 0.03947 | 14.4% | 0.2483 | 0.3565 | 0.1345 | 1 |
| n_agents=1 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 10 | 0.358 | 0.02938 | 8.2% | 0.2911 | 0.4013 | 0.1001 | 1 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 10 | 2.133 | 0.01831 | 0.9% | 2.106 | 2.159 | 0.06242 | 1 |
| n_agents=25 | core | core_cpu_pct (%) | 10 | 2.261 | 0.02623 | 1.2% | 2.233 | 2.311 | 0.08941 | 1 |
| n_agents=25 | core | frame_max_ms (ms) | 10 | 1.343 | 0.1316 | 9.8% | 1.2 | 1.673 | 0.4487 | 1 |
| n_agents=25 | core | frame_p50_ms (ms) | 10 | 0.5638 | 0.008671 | 1.5% | 0.5496 | 0.579 | 0.02955 | 1 |
| n_agents=25 | core | frame_p99_ms (ms) | 10 | 1.097 | 0.09844 | 9.0% | 0.9222 | 1.271 | 0.3355 | 1 |
| n_agents=25 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=25 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 10 | 0.2877 | 0.01475 | 5.1% | 0.2649 | 0.3079 | 0.05029 | 1 |
| n_agents=25 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 10 | 1.588 | 0.1439 | 9.1% | 1.252 | 1.761 | 0.4903 | 1 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 10 | 0.415 | 0.02174 | 5.2% | 0.381 | 0.4525 | 0.07409 | 1 |
| n_agents=2 | core | core_cpu_pct (%) | 10 | 0.2574 | 0.001065 | 0.4% | 0.2553 | 0.2584 | 0.00363 | 1 |
| n_agents=2 | core | frame_max_ms (ms) | 10 | 0.3141 | 0.03002 | 9.6% | 0.2627 | 0.3735 | 0.1023 | 1 |
| n_agents=2 | core | frame_p50_ms (ms) | 10 | 0.0936 | 0.0007358 | 0.8% | 0.09272 | 0.09499 | 0.002508 | 1 |
| n_agents=2 | core | frame_p99_ms (ms) | 10 | 0.2552 | 0.0168 | 6.6% | 0.2124 | 0.2743 | 0.05727 | 1 |
| n_agents=2 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=2 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 10 | 0.2846 | 0.04209 | 14.8% | 0.2499 | 0.3602 | 0.1434 | 1 |
| n_agents=2 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 10 | 0.4796 | 0.0195 | 4.1% | 0.4482 | 0.5167 | 0.06647 | 1 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 10 | 5.444 | 0.1167 | 2.1% | 5.295 | 5.686 | 0.3977 | 1 |
| n_agents=50 | core | core_cpu_pct (%) | 10 | 4.62 | 0.04609 | 1.0% | 4.561 | 4.695 | 0.1571 | 1 |
| n_agents=50 | core | frame_max_ms (ms) | 10 | 2.892 | 0.2764 | 9.6% | 2.428 | 3.249 | 0.9422 | 1 |
| n_agents=50 | core | frame_p50_ms (ms) | 10 | 1.508 | 0.01966 | 1.3% | 1.482 | 1.533 | 0.06701 | 1 |
| n_agents=50 | core | frame_p99_ms (ms) | 10 | 2.444 | 0.1399 | 5.7% | 2.308 | 2.792 | 0.4767 | 1 |
| n_agents=50 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=50 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 10 | 0.2959 | 0.02383 | 8.1% | 0.2621 | 0.3343 | 0.08123 | 1 |
| n_agents=50 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 10 | 3.692 | 0.1941 | 5.3% | 3.306 | 4.03 | 0.6615 | 1 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 10 | 0.6118 | 0.03481 | 5.7% | 0.5786 | 0.6928 | 0.1187 | 1 |
| n_agents=5 | core | core_cpu_pct (%) | 10 | 0.5105 | 0.01054 | 2.1% | 0.5023 | 0.5396 | 0.03593 | 1 |
| n_agents=5 | core | frame_max_ms (ms) | 10 | 0.4535 | 0.07462 | 16.5% | 0.3934 | 0.6462 | 0.2543 | 1 |
| n_agents=5 | core | frame_p50_ms (ms) | 10 | 0.1505 | 0.0013 | 0.9% | 0.1478 | 0.1522 | 0.004432 | 1 |
| n_agents=5 | core | frame_p99_ms (ms) | 10 | 0.3788 | 0.009945 | 2.6% | 0.3663 | 0.4005 | 0.0339 | 1 |
| n_agents=5 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=5 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 10 | 0.2778 | 0.04369 | 15.7% | 0.2499 | 0.3801 | 0.1489 | 1 |
| n_agents=5 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 10 | 0.5991 | 0.04692 | 7.8% | 0.5226 | 0.6642 | 0.1599 | 1 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 10 | 10.09 | 0.1811 | 1.8% | 9.807 | 10.32 | 0.6171 | 1 |
| n_agents=75 | core | core_cpu_pct (%) | 10 | 7.123 | 0.04564 | 0.6% | 7.062 | 7.193 | 0.1556 | 1 |
| n_agents=75 | core | frame_max_ms (ms) | 10 | 13.11 | 0.435 | 3.3% | 11.9 | 13.37 | 1.483 | 1 |
| n_agents=75 | core | frame_p50_ms (ms) | 10 | 2.486 | 0.02115 | 0.9% | 2.461 | 2.53 | 0.07208 | 1 |
| n_agents=75 | core | frame_p99_ms (ms) | 10 | 7.973 | 0.4882 | 6.1% | 6.863 | 8.546 | 1.664 | 1 |
| n_agents=75 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=75 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 10 | 0.4364 | 0.109 | 25.0% | 0.3132 | 0.6425 | 0.3716 | 1 |
| n_agents=75 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 10 | 5.932 | 0.1291 | 2.2% | 5.756 | 6.13 | 0.4401 | 1 |
