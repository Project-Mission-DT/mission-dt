# X0-E1 over 10 sessions: Frame compute time with N agents (E1 of Paper 1)

Each value is one session's median of its included trials. The half-width is that of the 99% prediction interval for one new session (the regression check of ADR 0004 uses the larger of it and the floor).

## Sessions

| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok | Failed | Limit failures |
|---|---|---|---|---|---|---|---|
| 20261221T011306Z | 2026-12-21T01:13:06+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T021035Z | 2026-12-21T02:10:35+00:00 | 5275d94 | no | no | 40 | 0 | 1 |
| 20261221T030812Z | 2026-12-21T03:08:12+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T040541Z | 2026-12-21T04:05:41+00:00 | 5275d94 | no | no | 40 | 0 | 1 |
| 20261221T050318Z | 2026-12-21T05:03:18+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T060051Z | 2026-12-21T06:00:51+00:00 | 5275d94 | no | no | 40 | 0 | 1 |
| 20261221T065822Z | 2026-12-21T06:58:22+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T075600Z | 2026-12-21T07:56:00+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T085331Z | 2026-12-21T08:53:31+00:00 | 5275d94 | no | no | 40 | 0 | 0 |
| 20261221T095102Z | 2026-12-21T09:51:02+00:00 | 5275d94 | no | no | 40 | 0 | 0 |

## Metrics

| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max | Half-width | Floor |
|---|---|---|---|---|---|---|---|---|---|---|
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 10 | 14.66 | 0.493 | 3.4% | 13.83 | 15.48 | 1.681 | 1 |
| n_agents=100 | core | core_cpu_pct (%) | 10 | 8.609 | 0.3992 | 4.6% | 8.114 | 9.32 | 1.361 | 1 |
| n_agents=100 | core | frame_max_ms (ms) | 10 | 24.65 | 2.961 | 12.0% | 20.79 | 30.95 | 10.09 | 1 |
| n_agents=100 | core | frame_p50_ms (ms) | 10 | 6.053 | 2.029 | 33.5% | 4.3 | 9.495 | 6.916 | 1 |
| n_agents=100 | core | frame_p99_ms (ms) | 10 | 18.46 | 2.791 | 15.1% | 13.68 | 22.68 | 9.512 | 1 |
| n_agents=100 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=100 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 10 | 0.5994 | 0.3043 | 50.8% | 0.2557 | 1.306 | 1.037 | 1 |
| n_agents=100 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 10 | 7.82 | 1.503 | 19.2% | 6.033 | 11.05 | 5.124 | 1 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 10 | 1.268 | 0.09697 | 7.6% | 1.134 | 1.435 | 0.3305 | 1 |
| n_agents=10 | core | core_cpu_pct (%) | 10 | 1.014 | 0.06835 | 6.7% | 0.9278 | 1.132 | 0.233 | 1 |
| n_agents=10 | core | frame_max_ms (ms) | 10 | 1.549 | 0.1424 | 9.2% | 1.404 | 1.771 | 0.4853 | 1 |
| n_agents=10 | core | frame_p50_ms (ms) | 10 | 0.3778 | 0.02571 | 6.8% | 0.3283 | 0.414 | 0.08763 | 1 |
| n_agents=10 | core | frame_p99_ms (ms) | 10 | 0.998 | 0.05819 | 5.8% | 0.9073 | 1.079 | 0.1983 | 1 |
| n_agents=10 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=10 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 10 | 0.2438 | 0.1798 | 73.8% | 0.1462 | 0.7464 | 0.6129 | 1 |
| n_agents=10 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 10 | 0.7504 | 0.1332 | 17.8% | 0.6166 | 0.998 | 0.4542 | 1 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 10 | 0.5738 | 0.04582 | 8.0% | 0.5109 | 0.6633 | 0.1562 | 1 |
| n_agents=1 | core | core_cpu_pct (%) | 10 | 0.3394 | 0.04355 | 12.8% | 0.276 | 0.3892 | 0.1485 | 1 |
| n_agents=1 | core | frame_max_ms (ms) | 10 | 0.3754 | 0.04836 | 12.9% | 0.3056 | 0.4537 | 0.1648 | 1 |
| n_agents=1 | core | frame_p50_ms (ms) | 10 | 0.1932 | 0.02167 | 11.2% | 0.1553 | 0.2302 | 0.07386 | 1 |
| n_agents=1 | core | frame_p99_ms (ms) | 10 | 0.2904 | 0.03884 | 13.4% | 0.242 | 0.3579 | 0.1324 | 1 |
| n_agents=1 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=1 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 10 | 0.6603 | 0.5461 | 82.7% | 0.1857 | 1.523 | 1.861 | 1 |
| n_agents=1 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 10 | 0.663 | 0.05929 | 8.9% | 0.5934 | 0.7436 | 0.2021 | 1 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 10 | 2.741 | 0.2262 | 8.3% | 2.446 | 3.127 | 0.7712 | 1 |
| n_agents=25 | core | core_cpu_pct (%) | 10 | 2.121 | 0.09136 | 4.3% | 1.97 | 2.262 | 0.3114 | 1 |
| n_agents=25 | core | frame_max_ms (ms) | 10 | 2.403 | 0.3491 | 14.5% | 1.96 | 3.063 | 1.19 | 1 |
| n_agents=25 | core | frame_p50_ms (ms) | 10 | 0.7166 | 0.04393 | 6.1% | 0.627 | 0.7798 | 0.1497 | 1 |
| n_agents=25 | core | frame_p99_ms (ms) | 10 | 1.756 | 0.1533 | 8.7% | 1.515 | 2.065 | 0.5224 | 1 |
| n_agents=25 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=25 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 10 | 0.4795 | 0.1721 | 35.9% | 0.2115 | 0.7028 | 0.5866 | 1 |
| n_agents=25 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 10 | 2.044 | 0.2107 | 10.3% | 1.79 | 2.436 | 0.718 | 1 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 10 | 0.6777 | 0.09138 | 13.5% | 0.5946 | 0.8712 | 0.3115 | 1 |
| n_agents=2 | core | core_cpu_pct (%) | 10 | 0.4383 | 0.03983 | 9.1% | 0.3655 | 0.4831 | 0.1358 | 1 |
| n_agents=2 | core | frame_max_ms (ms) | 10 | 0.7032 | 0.08766 | 12.5% | 0.5932 | 0.8873 | 0.2988 | 1 |
| n_agents=2 | core | frame_p50_ms (ms) | 10 | 0.2157 | 0.02044 | 9.5% | 0.1765 | 0.2375 | 0.06966 | 1 |
| n_agents=2 | core | frame_p99_ms (ms) | 10 | 0.3353 | 0.03767 | 11.2% | 0.2859 | 0.3993 | 0.1284 | 1 |
| n_agents=2 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=2 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 10 | 0.6155 | 0.5431 | 88.2% | 0.1413 | 1.956 | 1.851 | 1 |
| n_agents=2 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 10 | 0.6796 | 0.09155 | 13.5% | 0.5684 | 0.881 | 0.312 | 1 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 10 | 5.53 | 0.7972 | 14.4% | 4.578 | 6.655 | 2.717 | 1 |
| n_agents=50 | core | core_cpu_pct (%) | 10 | 4.108 | 0.1566 | 3.8% | 3.915 | 4.344 | 0.5337 | 1 |
| n_agents=50 | core | frame_max_ms (ms) | 10 | 8.485 | 1.004 | 11.8% | 7.108 | 10.16 | 3.423 | 1 |
| n_agents=50 | core | frame_p50_ms (ms) | 10 | 1.819 | 0.09875 | 5.4% | 1.692 | 1.98 | 0.3366 | 1 |
| n_agents=50 | core | frame_p99_ms (ms) | 10 | 7.02 | 0.3465 | 4.9% | 6.544 | 7.416 | 1.181 | 1 |
| n_agents=50 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=50 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 10 | 0.5355 | 0.3237 | 60.5% | 0.2339 | 1.11 | 1.103 | 1 |
| n_agents=50 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 10 | 2.846 | 0.4016 | 14.1% | 2.404 | 3.647 | 1.369 | 1 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 10 | 0.9729 | 0.08786 | 9.0% | 0.8733 | 1.102 | 0.2995 | 1 |
| n_agents=5 | core | core_cpu_pct (%) | 10 | 0.6681 | 0.04335 | 6.5% | 0.6155 | 0.7271 | 0.1478 | 1 |
| n_agents=5 | core | frame_max_ms (ms) | 10 | 0.9628 | 0.1847 | 19.2% | 0.7552 | 1.394 | 0.6294 | 1 |
| n_agents=5 | core | frame_p50_ms (ms) | 10 | 0.2774 | 0.02166 | 7.8% | 0.2372 | 0.3103 | 0.07382 | 1 |
| n_agents=5 | core | frame_p99_ms (ms) | 10 | 0.8004 | 0.05102 | 6.4% | 0.6988 | 0.8784 | 0.1739 | 1 |
| n_agents=5 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=5 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 10 | 0.5161 | 0.4613 | 89.4% | 0.1749 | 1.425 | 1.572 | 1 |
| n_agents=5 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 10 | 0.7132 | 0.1153 | 16.2% | 0.5023 | 0.8523 | 0.3931 | 1 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 10 | 8.772 | 0.5051 | 5.8% | 7.785 | 9.349 | 1.722 | 1 |
| n_agents=75 | core | core_cpu_pct (%) | 10 | 6.265 | 0.2526 | 4.0% | 5.907 | 6.583 | 0.8608 | 1 |
| n_agents=75 | core | frame_max_ms (ms) | 10 | 17.09 | 4.53 | 26.5% | 13.03 | 26.14 | 15.44 | 1 |
| n_agents=75 | core | frame_p50_ms (ms) | 10 | 6.147 | 0.1544 | 2.5% | 5.968 | 6.402 | 0.5263 | 1 |
| n_agents=75 | core | frame_p99_ms (ms) | 10 | 11.98 | 0.3993 | 3.3% | 11.34 | 12.63 | 1.361 | 1 |
| n_agents=75 | core | frames | 10 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=75 | core | overruns | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 10 | 0.6095 | 0.2338 | 38.4% | 0.4135 | 1.229 | 0.7969 | 1 |
| n_agents=75 | core | stale_pct (%) | 10 | 0.0005556 | 0.001757 | 316.2% | 0 | 0.005556 | 0.005989 | 1 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 10 | 5.871 | 0.3614 | 6.2% | 5.006 | 6.247 | 1.232 | 1 |
