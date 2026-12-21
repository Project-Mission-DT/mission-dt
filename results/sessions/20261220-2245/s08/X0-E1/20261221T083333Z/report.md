# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T083333Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.06691 | 0.06798 | 0.002324 | 0.06584 | 0.07167 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1913 | 0.2117 | 0.07232 | 0.1443 | 0.3319 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2146 | 0.2677 | 0.09673 | 0.1863 | 0.4222 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.3131 | 0.3011 | 0.03266 | 0.2463 | 0.3322 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3819 | 0.3858 | 0.03265 | 0.345 | 0.427 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.2882 | 0.3024 | 0.04331 | 0.2761 | 0.3788 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1676 | 0.164 | 0.0163 | 0.1367 | 0.1807 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.09423 | 0.09445 | 0.0005947 | 0.09382 | 0.09527 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2584 | 0.2415 | 0.05155 | 0.1564 | 0.2822 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3056 | 0.2799 | 0.0702 | 0.1601 | 0.3289 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.3214 | 0.3229 | 0.0107 | 0.3101 | 0.3394 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.4704 | 0.4467 | 0.05498 | 0.3583 | 0.4952 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4041 | 0.4066 | 0.0347 | 0.3672 | 0.4497 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2579 | 0.252 | 0.01611 | 0.2233 | 0.2623 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0.08368 | 0.1871 | 0 | 0.4184 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1508 | 0.1517 | 0.002135 | 0.1504 | 0.1555 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.374 | 0.394 | 0.04395 | 0.3738 | 0.4726 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.4572 | 0.4815 | 0.1042 | 0.385 | 0.6128 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.3027 | 0.3136 | 0.02095 | 0.2961 | 0.3413 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5398 | 0.5607 | 0.03631 | 0.5288 | 0.6104 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6008 | 0.5963 | 0.02647 | 0.5634 | 0.6316 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5087 | 0.515 | 0.01525 | 0.506 | 0.5422 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2419 | 0.2461 | 0.01001 | 0.2406 | 0.264 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5448 | 0.5518 | 0.0673 | 0.494 | 0.6577 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.7277 | 0.7406 | 0.06153 | 0.6865 | 0.8452 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.3175 | 0.3176 | 0.001971 | 0.3146 | 0.3194 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5589 | 0.5476 | 0.06718 | 0.437 | 0.6111 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9654 | 0.9763 | 0.05377 | 0.9158 | 1.048 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9518 | 0.9552 | 0.02498 | 0.9194 | 0.9882 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5622 | 0.5666 | 0.01769 | 0.5498 | 0.5965 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.086 | 1.025 | 0.1698 | 0.8018 | 1.207 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.31 | 1.297 | 0.1592 | 1.05 | 1.455 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.2937 | 0.3208 | 0.06842 | 0.268 | 0.439 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.635 | 1.596 | 0.127 | 1.377 | 1.704 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.125 | 2.131 | 0.03881 | 2.094 | 2.189 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.278 | 2.285 | 0.01159 | 2.275 | 2.3 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.493 | 1.494 | 0.03337 | 1.446 | 1.536 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.373 | 2.346 | 0.2191 | 2.011 | 2.585 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 3.015 | 2.935 | 0.3888 | 2.519 | 3.498 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.293 | 0.3164 | 0.05476 | 0.2832 | 0.4127 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.625 | 3.661 | 0.08697 | 3.577 | 3.772 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.553 | 5.567 | 0.09904 | 5.476 | 5.711 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.611 | 4.607 | 0.02453 | 4.576 | 4.634 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.51 | 2.507 | 0.04895 | 2.438 | 2.556 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 8.11 | 7.46 | 1.06 | 5.995 | 8.29 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 11.9 | 11.83 | 3.166 | 8.607 | 16.31 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.3484 | 0.4036 | 0.09409 | 0.3174 | 0.516 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.068 | 6.07 | 0.1635 | 5.828 | 6.24 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.18 | 10.16 | 0.1156 | 10 | 10.28 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.157 | 7.147 | 0.05786 | 7.072 | 7.213 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.543 | 6.496 | 0.1246 | 6.34 | 6.648 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 13.39 | 13.97 | 1.501 | 12.1 | 15.61 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 18.93 | 19 | 0.5607 | 18.36 | 19.87 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4569 | 0.5714 | 0.1645 | 0.444 | 0.7777 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 9.419 | 9.383 | 0.2133 | 9.056 | 9.605 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 11 | 11.12 | 0.6491 | 10.57 | 12.24 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.2 | 10.19 | 0.05877 | 10.11 | 10.28 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
