# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T093134Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.06636 | 0.06619 | 0.0006316 | 0.06538 | 0.06693 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1878 | 0.1927 | 0.01488 | 0.1776 | 0.2102 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2195 | 0.2439 | 0.05646 | 0.1878 | 0.3276 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.318 | 0.3319 | 0.03619 | 0.2996 | 0.3868 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3748 | 0.3604 | 0.03673 | 0.2968 | 0.3896 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.3269 | 0.3153 | 0.04792 | 0.2625 | 0.3655 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1668 | 0.1661 | 0.001126 | 0.1643 | 0.1669 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.09402 | 0.0937 | 0.0006579 | 0.09269 | 0.09421 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2449 | 0.2359 | 0.03464 | 0.1804 | 0.2646 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3165 | 0.3166 | 0.013 | 0.3004 | 0.3355 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.3438 | 0.3433 | 0.01304 | 0.3255 | 0.3585 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.4671 | 0.4668 | 0.02744 | 0.4289 | 0.499 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4368 | 0.4286 | 0.03766 | 0.3705 | 0.4706 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.257 | 0.2512 | 0.01446 | 0.2254 | 0.2596 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0.08351 | 0.1867 | 0 | 0.4175 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1516 | 0.1535 | 0.004474 | 0.1498 | 0.1603 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.3799 | 0.3933 | 0.02892 | 0.3682 | 0.4396 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.6462 | 0.593 | 0.1463 | 0.4156 | 0.7329 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.3212 | 0.3329 | 0.0225 | 0.3159 | 0.3694 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5999 | 0.5767 | 0.07388 | 0.4873 | 0.6487 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.5953 | 0.6106 | 0.04649 | 0.5584 | 0.6835 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5098 | 0.5185 | 0.01574 | 0.5065 | 0.5428 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2399 | 0.2455 | 0.01339 | 0.2386 | 0.2695 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5406 | 0.5382 | 0.0376 | 0.4951 | 0.5948 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.682 | 0.6925 | 0.0255 | 0.666 | 0.7327 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.343 | 0.3363 | 0.03748 | 0.2901 | 0.3759 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5872 | 0.6139 | 0.07541 | 0.5472 | 0.7162 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9296 | 0.938 | 0.02638 | 0.9122 | 0.982 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9264 | 0.934 | 0.01714 | 0.9189 | 0.9534 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5727 | 0.5734 | 0.01201 | 0.5575 | 0.5898 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 0.9222 | 1.053 | 0.2753 | 0.8906 | 1.536 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.227 | 1.335 | 0.3248 | 1.043 | 1.835 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.3079 | 0.3243 | 0.04608 | 0.2926 | 0.4037 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.602 | 1.625 | 0.1705 | 1.408 | 1.88 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.128 | 2.116 | 0.06639 | 2.021 | 2.182 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.26 | 2.27 | 0.03579 | 2.232 | 2.322 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.482 | 1.48 | 0.05878 | 1.391 | 1.539 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.308 | 2.319 | 0.212 | 2.013 | 2.595 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 2.428 | 2.846 | 0.7051 | 2.165 | 3.637 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.2741 | 0.2772 | 0.01829 | 0.2609 | 0.3057 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.306 | 3.364 | 0.1498 | 3.234 | 3.62 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.316 | 5.322 | 0.08434 | 5.205 | 5.403 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.577 | 4.581 | 0.04571 | 4.535 | 4.631 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.461 | 2.472 | 0.06234 | 2.414 | 2.577 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 7.558 | 7.589 | 0.689 | 6.536 | 8.36 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.17 | 12.42 | 2.183 | 8.578 | 14.03 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.363 | 0.3863 | 0.08433 | 0.2927 | 0.521 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 5.873 | 5.87 | 0.1245 | 5.747 | 6.061 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 9.994 | 9.982 | 0.1787 | 9.806 | 10.24 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.075 | 7.084 | 0.02785 | 7.057 | 7.125 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.843 | 7.019 | 0.3812 | 6.64 | 7.577 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 13.85 | 14.51 | 1.647 | 12.71 | 16.69 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 18.35 | 18.43 | 0.9773 | 17.47 | 20.04 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4024 | 0.407 | 0.0866 | 0.2948 | 0.5375 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 8.772 | 8.436 | 0.7764 | 7.122 | 9.076 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 10.64 | 10.91 | 0.606 | 10.35 | 11.83 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.08 | 10.13 | 0.1568 | 10.02 | 10.4 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
