# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T021035Z
- Code: 5275d94ede069c2502952453282cd4a0c4b56013 on main
- Machine: AMD EPYC-Milan Processor, 4 logical CPUs (1 usable), Linux-6.8.0-155-generic-x86_64-with-glibc2.39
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.1913 | 0.1965 | 0.01721 | 0.1762 | 0.2214 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.2906 | 0.3049 | 0.04695 | 0.261 | 0.3798 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.4537 | 0.7903 | 0.8194 | 0.2673 | 2.238 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.2821 | 0.5453 | 0.4449 | 0.1675 | 1.145 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7403 | 0.7166 | 0.11 | 0.5789 | 0.8535 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.5808 | 0.5825 | 0.04648 | 0.5124 | 0.6297 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.3396 | 0.3438 | 0.01118 | 0.3329 | 0.3621 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.2169 | 0.2225 | 0.02089 | 0.195 | 0.2474 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.3274 | 0.3674 | 0.09572 | 0.306 | 0.5353 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.7159 | 0.7436 | 0.1477 | 0.6275 | 0.9941 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.5417 | 0.6406 | 0.6221 | 0.1551 | 1.673 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6833 | 0.6564 | 0.08149 | 0.5171 | 0.7272 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.6816 | 0.7106 | 0.1194 | 0.5879 | 0.8361 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.442 | 0.4408 | 0.0296 | 0.4079 | 0.4806 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.2924 | 0.2856 | 0.01579 | 0.2618 | 0.3012 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.7701 | 0.7961 | 0.1047 | 0.7235 | 0.979 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.8177 | 0.9236 | 0.2534 | 0.7848 | 1.376 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.8381 | 0.9768 | 0.8761 | 0.1759 | 2.225 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6909 | 0.675 | 0.1154 | 0.5271 | 0.8366 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.9332 | 0.9237 | 0.05652 | 0.8452 | 0.9756 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.6754 | 0.6802 | 0.02086 | 0.6614 | 0.711 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.3711 | 0.3775 | 0.024 | 0.355 | 0.4033 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.963 | 0.9571 | 0.01215 | 0.9372 | 0.9661 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 1.409 | 1.365 | 0.09198 | 1.224 | 1.455 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.1551 | 0.2142 | 0.1404 | 0.1332 | 0.4624 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.998 | 0.8623 | 0.2715 | 0.5465 | 1.155 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 1.205 | 1.211 | 0.03222 | 1.175 | 1.263 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.017 | 1.014 | 0.0323 | 0.9738 | 1.045 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.7394 | 0.7377 | 0.01017 | 0.7216 | 0.749 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.771 | 1.8 | 0.3662 | 1.375 | 2.375 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 2.607 | 2.49 | 0.737 | 1.687 | 3.424 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.6896 | 0.6877 | 0.3838 | 0.2308 | 1.232 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.908 | 2.1 | 0.2879 | 1.877 | 2.49 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.784 | 2.909 | 0.2627 | 2.673 | 3.337 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.156 | 2.175 | 0.0543 | 2.108 | 2.235 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.792 | 1.806 | 0.05996 | 1.725 | 1.883 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 6.803 | 6.873 | 0.3845 | 6.482 | 7.516 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 8.115 | 8.537 | 1.564 | 7.133 | 11.22 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.6716 | 1.031 | 0.8242 | 0.4666 | 2.428 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 2.736 | 2.84 | 0.363 | 2.516 | 3.456 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.098 | 5.388 | 0.6229 | 4.788 | 6.247 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.048 | 4.068 | 0.05104 | 4.03 | 4.157 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 6.13 | 6.111 | 0.2531 | 5.782 | 6.397 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 12.63 | 12.32 | 1.398 | 10.57 | 13.8 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 15.19 | 18.43 | 8.801 | 10.71 | 32.41 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.5543 | 0.8045 | 0.6585 | 0.2917 | 1.878 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 5.8 | 5.681 | 0.7749 | 4.825 | 6.579 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 8.806 | 8.991 | 0.8508 | 8.111 | 10.03 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 6.318 | 6.361 | 0.1471 | 6.202 | 6.593 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0.4 | 0.8944 | 0 | 2 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 5.035 | 5.847 | 2.096 | 4.476 | 9.533 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 18.8 | 19.67 | 2.983 | 17.54 | 24.77 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 26.96 | 52.8 | 58.66 | 24 | 157.7 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.5043 | 0.9598 | 1.24 | 0.2449 | 3.165 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 8.036 | 7.789 | 0.7751 | 6.976 | 8.684 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 14.69 | 14.58 | 1.121 | 12.8 | 15.76 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 8.683 | 8.758 | 0.2399 | 8.474 | 9.008 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0.13 | 0.2907 | 0 | 0.65 |

## Limits

- FAIL: trial 24 (seed 3, core, {"n_agents": 100}): overruns = 2, required <= 0
