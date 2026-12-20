# X0-E1 over 5 sessions: Frame compute time with N agents (E1 of Paper 1)

Each value is one session's median of its included trials. The half-width is that of the 99% prediction interval for one new session (the regression check of ADR 0004 uses the larger of it and the floor).

## Sessions

| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok | Failed | Limit failures |
|---|---|---|---|---|---|---|---|
| 20261220T165835Z | 2026-12-20T16:58:35+00:00 | 75388e0 | no | no | 40 | 0 | 0 |
| 20261220T175638Z | 2026-12-20T17:56:38+00:00 | 75388e0 | no | no | 40 | 0 | 0 |
| 20261220T185437Z | 2026-12-20T18:54:37+00:00 | 75388e0 | no | no | 40 | 0 | 0 |
| 20261220T195237Z | 2026-12-20T19:52:37+00:00 | 75388e0 | no | no | 40 | 0 | 0 |
| 20261220T205038Z | 2026-12-20T20:50:38+00:00 | 75388e0 | no | no | 40 | 0 | 0 |

## Metrics

| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max | Half-width | Floor |
|---|---|---|---|---|---|---|---|---|---|---|
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 11.19 | 0.4505 | 4.0% | 10.39 | 11.44 | 2.272 | 1 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.25 | 0.05667 | 0.6% | 10.16 | 10.32 | 0.2858 | 1 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 18.44 | 0.5877 | 3.2% | 17.9 | 19.22 | 2.964 | 1 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.656 | 0.2087 | 3.1% | 6.345 | 6.856 | 1.052 | 1 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 14.55 | 0.7654 | 5.3% | 13.98 | 15.54 | 3.861 | 1 |
| n_agents=100 | core | frames | 5 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4797 | 0.0319 | 6.7% | 0.4347 | 0.5129 | 0.1609 | 1 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 9.174 | 0.2006 | 2.2% | 8.849 | 9.347 | 1.012 | 1 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9815 | 0.008081 | 0.8% | 0.9718 | 0.9885 | 0.04076 | 1 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9635 | 0.003403 | 0.4% | 0.96 | 0.9678 | 0.01716 | 1 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.7411 | 0.01806 | 2.4% | 0.7234 | 0.7636 | 0.0911 | 1 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2474 | 0.002991 | 1.2% | 0.2451 | 0.2525 | 0.01508 | 1 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5709 | 0.04081 | 7.1% | 0.5142 | 0.6282 | 0.2058 | 1 |
| n_agents=10 | core | frames | 5 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.3308 | 0.03624 | 11.0% | 0.2885 | 0.378 | 0.1828 | 1 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6559 | 0.04859 | 7.4% | 0.6053 | 0.7291 | 0.2451 | 1 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.3115 | 0.02424 | 7.8% | 0.2921 | 0.3533 | 0.1223 | 1 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1725 | 0.0006938 | 0.4% | 0.1717 | 0.1734 | 0.003499 | 1 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2893 | 0.03163 | 10.9% | 0.2442 | 0.3211 | 0.1595 | 1 |
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.07068 | 0.001168 | 1.7% | 0.06918 | 0.0723 | 0.005892 | 1 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1998 | 0.02431 | 12.2% | 0.1646 | 0.2291 | 0.1226 | 1 |
| n_agents=1 | core | frames | 5 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=1 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.3358 | 0.03195 | 9.5% | 0.2932 | 0.3794 | 0.1612 | 1 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.384 | 0.01152 | 3.0% | 0.3653 | 0.3958 | 0.05809 | 1 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.205 | 0.04295 | 1.9% | 2.175 | 2.28 | 0.2166 | 1 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.291 | 0.01889 | 0.8% | 2.269 | 2.32 | 0.09526 | 1 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.378 | 0.126 | 9.1% | 1.259 | 1.569 | 0.6355 | 1 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5737 | 0.008718 | 1.5% | 0.5663 | 0.5876 | 0.04397 | 1 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.174 | 0.1019 | 8.7% | 1.011 | 1.282 | 0.5138 | 1 |
| n_agents=25 | core | frames | 5 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.3158 | 0.03767 | 11.9% | 0.2717 | 0.3753 | 0.19 | 1 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.707 | 0.07281 | 4.3% | 1.593 | 1.785 | 0.3672 | 1 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4209 | 0.01309 | 3.1% | 0.4067 | 0.4401 | 0.066 | 1 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2652 | 0.003654 | 1.4% | 0.261 | 0.2704 | 0.01843 | 1 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3365 | 0.02161 | 6.4% | 0.3125 | 0.3619 | 0.109 | 1 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.09823 | 0.001181 | 1.2% | 0.097 | 0.09975 | 0.005954 | 1 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.279 | 0.0145 | 5.2% | 0.2668 | 0.2976 | 0.07312 | 1 |
| n_agents=2 | core | frames | 5 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.3398 | 0.0153 | 4.5% | 0.3165 | 0.3559 | 0.07718 | 1 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5204 | 0.01542 | 3.0% | 0.5052 | 0.5405 | 0.07775 | 1 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.46 | 0.1087 | 2.0% | 5.36 | 5.615 | 0.5482 | 1 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.678 | 0.02041 | 0.4% | 4.661 | 4.71 | 0.1029 | 1 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 2.908 | 0.1423 | 4.9% | 2.727 | 3.121 | 0.7179 | 1 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.535 | 0.02443 | 1.6% | 1.506 | 1.567 | 0.1232 | 1 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.469 | 0.1176 | 4.8% | 2.344 | 2.628 | 0.5933 | 1 |
| n_agents=50 | core | frames | 5 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3223 | 0.01727 | 5.4% | 0.2961 | 0.3422 | 0.08712 | 1 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.712 | 0.0873 | 2.4% | 3.574 | 3.792 | 0.4403 | 1 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6383 | 0.01653 | 2.6% | 0.6213 | 0.6557 | 0.08339 | 1 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5223 | 0.01363 | 2.6% | 0.5127 | 0.546 | 0.06872 | 1 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.5047 | 0.0322 | 6.4% | 0.4697 | 0.5488 | 0.1624 | 1 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1566 | 0.002567 | 1.6% | 0.1533 | 0.1593 | 0.01295 | 1 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.4061 | 0.03163 | 7.8% | 0.3745 | 0.4579 | 0.1595 | 1 |
| n_agents=5 | core | frames | 5 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.3323 | 0.02866 | 8.6% | 0.2975 | 0.3669 | 0.1446 | 1 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6689 | 0.03699 | 5.5% | 0.6242 | 0.7031 | 0.1866 | 1 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.24 | 0.1797 | 1.8% | 10.02 | 10.43 | 0.9066 | 1 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.225 | 0.07132 | 1.0% | 7.129 | 7.307 | 0.3597 | 1 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.45 | 0.3739 | 2.8% | 13.05 | 14.06 | 1.886 | 1 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.504 | 0.02287 | 0.9% | 2.466 | 2.527 | 0.1153 | 1 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 8.718 | 0.6149 | 7.1% | 8.175 | 9.732 | 3.101 | 1 |
| n_agents=75 | core | frames | 5 | 240 | 0 | 0.0% | 240 | 240 | 0 | 0 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.4157 | 0.05453 | 13.1% | 0.3545 | 0.5041 | 0.275 | 1 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.05 | 0.1081 | 1.8% | 5.879 | 6.143 | 0.5452 | 1 |
