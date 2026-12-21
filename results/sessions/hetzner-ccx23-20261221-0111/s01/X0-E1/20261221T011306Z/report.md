# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T011306Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.1828 | 0.1746 | 0.02297 | 0.1357 | 0.1943 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.242 | 0.2947 | 0.1176 | 0.2201 | 0.503 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.3223 | 0.8691 | 1.105 | 0.2534 | 2.828 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 1.523 | 1.189 | 0.9794 | 0.1494 | 2.233 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5999 | 0.5958 | 0.03443 | 0.5479 | 0.6435 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.5615 | 0.5883 | 0.1671 | 0.4058 | 0.8342 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.296 | 0.295 | 0.02674 | 0.2552 | 0.3298 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.1958 | 0.1913 | 0.02771 | 0.1458 | 0.2189 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.3147 | 0.3767 | 0.1436 | 0.2526 | 0.5907 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.6234 | 0.6344 | 0.05484 | 0.5661 | 0.7141 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.1413 | 0.3064 | 0.3745 | 0.1214 | 0.9759 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6428 | 0.6255 | 0.1173 | 0.4506 | 0.7777 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.6735 | 0.6616 | 0.1442 | 0.4826 | 0.874 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.4049 | 0.3912 | 0.0447 | 0.3127 | 0.4222 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.2692 | 0.2616 | 0.03348 | 0.2033 | 0.2862 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.7626 | 0.7953 | 0.1272 | 0.647 | 0.9918 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.893 | 0.9716 | 0.2636 | 0.6779 | 1.347 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.2374 | 0.4605 | 0.5342 | 0.1368 | 1.411 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7977 | 0.843 | 0.2635 | 0.5844 | 1.284 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.9184 | 1.042 | 0.2856 | 0.798 | 1.52 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.6288 | 0.6362 | 0.06821 | 0.5621 | 0.7471 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.3548 | 0.3462 | 0.05894 | 0.2753 | 0.4219 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.9073 | 1.025 | 0.2743 | 0.8271 | 1.506 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 1.453 | 1.581 | 0.4436 | 1.285 | 2.363 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.1965 | 0.5896 | 0.8088 | 0.1321 | 2.022 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6914 | 1.044 | 0.6657 | 0.648 | 2.209 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 1.228 | 1.512 | 0.7218 | 1.052 | 2.787 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9432 | 0.9875 | 0.1613 | 0.8595 | 1.259 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.6937 | 0.6706 | 0.05337 | 0.6095 | 0.7317 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.71 | 1.783 | 0.2418 | 1.546 | 2.186 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 2.586 | 2.543 | 0.4905 | 1.734 | 3.007 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.3225 | 0.3846 | 0.1936 | 0.1421 | 0.6479 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.87 | 1.819 | 0.333 | 1.375 | 2.178 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.446 | 2.404 | 0.2139 | 2.141 | 2.698 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.039 | 2 | 0.07055 | 1.921 | 2.071 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.692 | 1.718 | 0.1036 | 1.591 | 1.871 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 6.909 | 6.754 | 0.3487 | 6.255 | 7.129 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 7.108 | 7.323 | 0.7691 | 6.666 | 8.481 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.2339 | 0.316 | 0.1624 | 0.1823 | 0.5474 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 2.429 | 2.59 | 0.5133 | 2.146 | 3.476 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 4.578 | 4.854 | 0.5431 | 4.418 | 5.717 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 3.945 | 3.921 | 0.08305 | 3.829 | 4.015 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 5.997 | 5.821 | 0.362 | 5.344 | 6.135 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 11.6 | 11.48 | 0.4465 | 10.77 | 11.9 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 15.52 | 17.52 | 5.889 | 11.78 | 23.92 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.4573 | 0.5129 | 0.2627 | 0.2888 | 0.9552 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 5.006 | 4.842 | 0.6674 | 3.885 | 5.494 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 8.872 | 8.596 | 0.8939 | 7.554 | 9.533 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 6.056 | 5.965 | 0.1968 | 5.715 | 6.186 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 4.302 | 4.361 | 0.1778 | 4.149 | 4.546 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 14.74 | 15.86 | 2.357 | 13.75 | 19.73 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 21.28 | 20.63 | 1.15 | 19.37 | 21.65 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4356 | 0.4332 | 0.1745 | 0.1776 | 0.6531 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 6.033 | 6.105 | 0.7734 | 5.175 | 7.124 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 13.83 | 13.84 | 0.6149 | 13.23 | 14.62 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 8.121 | 8.144 | 0.2254 | 7.917 | 8.385 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
