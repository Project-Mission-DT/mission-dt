# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T102937Z
- Code: 5275d94ede069c2502952453282cd4a0c4b56013 on main
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 30 s run with one seed).
- A trial counts only if the core ran it to the end; failed trials are reported, never repeated silently.
- Pass: in every trial, frame_p99_ms <= 125 and overruns = 0.
- Regression check against baseline sessions (ADR 0004): the session median of a directed metric may not exceed the 99% prediction bound of one new session, and never counts below its floor; a regression is a deviation found again in a second session of the same code.
- Run on the reference machine (decision D42), inside WSL2, pinned to one core with taskset -c 0.

## Trials

Evaluation trials planned 40: included 40, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| n_agents=1 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=1 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.06551 | 0.06566 | 0.0002391 | 0.06544 | 0.06599 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1862 | 0.1856 | 0.0202 | 0.1615 | 0.2162 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2366 | 0.2387 | 0.04792 | 0.1898 | 0.3169 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.3565 | 0.3538 | 0.01239 | 0.3339 | 0.3675 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3483 | 0.3663 | 0.04089 | 0.324 | 0.4292 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.3331 | 0.3288 | 0.04476 | 0.2747 | 0.3843 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1652 | 0.153 | 0.01727 | 0.1338 | 0.1664 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.09272 | 0.09265 | 0.0004085 | 0.09222 | 0.09316 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.265 | 0.2558 | 0.05516 | 0.1812 | 0.3245 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3429 | 0.3132 | 0.0711 | 0.1944 | 0.378 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.3602 | 0.3589 | 0.03164 | 0.3237 | 0.4044 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.4482 | 0.4352 | 0.03879 | 0.3824 | 0.4735 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.381 | 0.3712 | 0.02998 | 0.324 | 0.4044 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2583 | 0.2576 | 0.001328 | 0.2556 | 0.2588 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0.125 | 0.2795 | 0 | 0.625 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1489 | 0.1491 | 0.0008163 | 0.1483 | 0.1504 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.3703 | 0.3694 | 0.007324 | 0.3607 | 0.3795 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.4074 | 0.4231 | 0.04989 | 0.3766 | 0.5029 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.3801 | 0.3522 | 0.05303 | 0.2596 | 0.3842 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6642 | 0.6336 | 0.09466 | 0.4745 | 0.7029 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.5832 | 0.6014 | 0.04174 | 0.5605 | 0.6609 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5055 | 0.5055 | 0.02221 | 0.4759 | 0.5384 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2419 | 0.2479 | 0.01047 | 0.2384 | 0.2603 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5045 | 0.5141 | 0.03678 | 0.4829 | 0.5716 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.6942 | 0.6902 | 0.02056 | 0.6593 | 0.7132 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.3714 | 0.4499 | 0.2134 | 0.3242 | 0.8299 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6227 | 0.6837 | 0.1701 | 0.5217 | 0.9658 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9332 | 0.9321 | 0.02025 | 0.9077 | 0.952 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9503 | 0.9415 | 0.01743 | 0.9228 | 0.96 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5673 | 0.5657 | 0.00708 | 0.555 | 0.5743 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.136 | 1.123 | 0.1838 | 0.858 | 1.337 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.293 | 1.297 | 0.2847 | 0.904 | 1.653 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.3041 | 0.3025 | 0.02977 | 0.2534 | 0.329 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.478 | 1.461 | 0.1299 | 1.33 | 1.631 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.118 | 2.12 | 0.04939 | 2.074 | 2.199 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.278 | 2.28 | 0.004732 | 2.276 | 2.287 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.488 | 1.478 | 0.05007 | 1.429 | 1.549 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.332 | 2.421 | 0.3873 | 1.893 | 2.938 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 3.237 | 3.601 | 0.7421 | 2.974 | 4.637 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.2968 | 0.362 | 0.149 | 0.2824 | 0.6279 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.67 | 3.633 | 0.1738 | 3.448 | 3.814 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.409 | 5.425 | 0.08849 | 5.343 | 5.571 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.583 | 4.607 | 0.05535 | 4.571 | 4.704 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.476 | 2.472 | 0.01659 | 2.448 | 2.488 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 8.014 | 6.957 | 1.92 | 3.655 | 8.21 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.22 | 11.9 | 2.446 | 8.047 | 13.88 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.3132 | 0.304 | 0.03416 | 0.2648 | 0.3481 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 5.857 | 5.801 | 0.2326 | 5.408 | 5.981 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 9.936 | 9.866 | 0.2697 | 9.417 | 10.13 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.062 | 7.092 | 0.1533 | 6.928 | 7.345 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.905 | 6.894 | 0.5825 | 6.285 | 7.73 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 16.02 | 15.31 | 1.733 | 12.68 | 16.96 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 18.57 | 18.15 | 1.195 | 16.35 | 19.38 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.6269 | 0.5821 | 0.1691 | 0.3821 | 0.8006 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 8.995 | 9.079 | 0.3449 | 8.798 | 9.658 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 11 | 10.96 | 0.4015 | 10.42 | 11.39 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.09 | 10.06 | 0.07842 | 9.965 | 10.13 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
