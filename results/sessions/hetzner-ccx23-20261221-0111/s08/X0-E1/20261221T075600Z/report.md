# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T075600Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.2145 | 0.2183 | 0.01255 | 0.2053 | 0.233 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.3494 | 0.3378 | 0.0403 | 0.2821 | 0.3875 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.3671 | 0.4494 | 0.2353 | 0.2921 | 0.8663 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 1.011 | 0.835 | 0.6135 | 0.1758 | 1.564 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7436 | 0.7401 | 0.0655 | 0.6773 | 0.8321 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.5853 | 0.6341 | 0.1303 | 0.5345 | 0.8488 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.3877 | 0.3885 | 0.01031 | 0.3732 | 0.4 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.2348 | 0.2336 | 0.01191 | 0.2185 | 0.2468 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.3376 | 0.3685 | 0.06434 | 0.3205 | 0.4754 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.6307 | 0.6058 | 0.1921 | 0.3476 | 0.8644 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.3012 | 0.8726 | 0.8977 | 0.1546 | 2.003 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7615 | 0.7347 | 0.07946 | 0.6359 | 0.8235 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.8712 | 0.8263 | 0.1289 | 0.6821 | 0.947 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.4831 | 0.4689 | 0.02686 | 0.4242 | 0.4872 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.3103 | 0.3079 | 0.01409 | 0.2854 | 0.3198 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.8359 | 0.7999 | 0.1496 | 0.5465 | 0.9463 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.9149 | 1.074 | 0.3111 | 0.8708 | 1.61 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 1.425 | 1.132 | 0.913 | 0.1497 | 2.075 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.8523 | 0.9048 | 0.1995 | 0.7465 | 1.245 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 1.054 | 1.046 | 0.1219 | 0.843 | 1.152 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.7232 | 0.722 | 0.02423 | 0.6902 | 0.7462 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0.08347 | 0.1867 | 0 | 0.4174 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.414 | 0.4039 | 0.02027 | 0.3746 | 0.4208 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.9844 | 0.9869 | 0.03251 | 0.9436 | 1.022 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 1.543 | 1.484 | 0.1546 | 1.256 | 1.652 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.1957 | 0.5137 | 0.7494 | 0.156 | 1.854 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.9449 | 0.9324 | 0.2298 | 0.6878 | 1.174 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 1.33 | 1.351 | 0.06643 | 1.277 | 1.456 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.132 | 1.102 | 0.06279 | 1.029 | 1.167 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.7798 | 0.7667 | 0.03993 | 0.7092 | 0.811 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 2.065 | 2.191 | 0.7453 | 1.566 | 3.465 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 2.464 | 2.844 | 0.9618 | 2.047 | 4.456 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.7028 | 1.053 | 0.8589 | 0.1874 | 2.068 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 2.436 | 2.495 | 0.4925 | 2.068 | 3.28 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 3.127 | 3.075 | 0.1468 | 2.829 | 3.203 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.262 | 2.268 | 0.09765 | 2.13 | 2.379 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.98 | 1.954 | 0.05461 | 1.867 | 1.999 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 7.374 | 7.514 | 1.149 | 6.648 | 9.47 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 10.16 | 9.212 | 1.967 | 6.823 | 11.37 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 1.056 | 1.136 | 0.8314 | 0.1781 | 2.392 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.647 | 3.574 | 0.358 | 3.075 | 4.058 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 6.655 | 6.723 | 0.3898 | 6.333 | 7.377 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.32 | 4.337 | 0.1288 | 4.17 | 4.477 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 6.062 | 6.129 | 0.3199 | 5.688 | 6.54 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 12.34 | 12.22 | 0.7886 | 11.24 | 13.11 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 21.57 | 19.67 | 5.967 | 12.96 | 25.54 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.4413 | 0.5788 | 0.3051 | 0.2839 | 0.9134 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 5.614 | 5.73 | 0.6716 | 5.003 | 6.827 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 8.477 | 8.454 | 0.7847 | 7.352 | 9.242 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 6.563 | 6.629 | 0.1756 | 6.469 | 6.857 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0.03111 | 0.06651 | 0 | 0.15 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 7.718 | 7.351 | 1.32 | 5.071 | 8.302 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 20.66 | 20.14 | 0.8731 | 18.87 | 20.82 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 23.34 | 29.83 | 14.22 | 21.33 | 55.04 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.6626 | 2.196 | 3.49 | 0.4751 | 8.437 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 8.448 | 9.187 | 2.209 | 7.368 | 13.02 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 14.83 | 15.32 | 1.256 | 14.31 | 17.5 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 8.921 | 8.907 | 0.07811 | 8.787 | 9.001 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0.09918 | 0.2218 | 0 | 0.4959 |

## Limits

- All declared limits hold.
