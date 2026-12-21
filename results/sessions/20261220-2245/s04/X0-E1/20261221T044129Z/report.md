# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T044129Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.0654 | 0.06563 | 0.0004445 | 0.06533 | 0.0664 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1849 | 0.1928 | 0.01965 | 0.1822 | 0.2278 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2485 | 0.255 | 0.08084 | 0.1878 | 0.3884 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.2511 | 0.2519 | 0.002986 | 0.2493 | 0.257 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3424 | 0.3516 | 0.01391 | 0.3405 | 0.3681 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.2782 | 0.2822 | 0.01832 | 0.2661 | 0.3128 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1652 | 0.1586 | 0.01509 | 0.1316 | 0.1658 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.0928 | 0.09294 | 0.0005149 | 0.0923 | 0.0937 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2609 | 0.2505 | 0.02804 | 0.2075 | 0.2738 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.2956 | 0.2863 | 0.01762 | 0.2665 | 0.3019 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.2499 | 0.2508 | 0.004823 | 0.2459 | 0.2588 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.4923 | 0.4661 | 0.0511 | 0.3967 | 0.51 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4129 | 0.4047 | 0.05307 | 0.3228 | 0.4704 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2558 | 0.2559 | 0.001438 | 0.2541 | 0.2578 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1508 | 0.1525 | 0.004062 | 0.1488 | 0.1592 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.4005 | 0.4095 | 0.04818 | 0.3642 | 0.4795 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.4519 | 0.4761 | 0.06003 | 0.4119 | 0.5616 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.2524 | 0.2545 | 0.007897 | 0.2479 | 0.2678 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6304 | 0.5794 | 0.09478 | 0.4661 | 0.6685 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.5786 | 0.5898 | 0.02866 | 0.5569 | 0.6261 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5076 | 0.5243 | 0.0247 | 0.5055 | 0.5543 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2378 | 0.2384 | 0.001906 | 0.2364 | 0.2413 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5467 | 0.5653 | 0.05494 | 0.5157 | 0.6481 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.6914 | 0.7017 | 0.02568 | 0.6751 | 0.7398 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.2513 | 0.2545 | 0.006605 | 0.2503 | 0.266 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6111 | 0.6022 | 0.06455 | 0.5023 | 0.6809 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.946 | 0.9586 | 0.03021 | 0.9258 | 0.9987 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.947 | 0.9366 | 0.01797 | 0.9155 | 0.9519 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5533 | 0.557 | 0.01002 | 0.5477 | 0.573 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.126 | 1.155 | 0.154 | 1.024 | 1.411 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.353 | 1.343 | 0.1419 | 1.17 | 1.518 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.284 | 0.2888 | 0.03458 | 0.2492 | 0.3446 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.706 | 1.737 | 0.07658 | 1.666 | 1.838 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.159 | 2.164 | 0.0728 | 2.091 | 2.249 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.233 | 2.246 | 0.04395 | 2.201 | 2.298 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.52 | 1.502 | 0.04745 | 1.419 | 1.54 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.387 | 2.35 | 0.2114 | 2.016 | 2.604 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 2.728 | 2.754 | 0.3188 | 2.413 | 3.152 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3111 | 0.3171 | 0.02873 | 0.2776 | 0.3554 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.791 | 3.724 | 0.09876 | 3.604 | 3.801 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.404 | 5.429 | 0.1007 | 5.307 | 5.565 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.633 | 4.619 | 0.02117 | 4.587 | 4.636 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.476 | 2.489 | 0.04628 | 2.456 | 2.569 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 8.246 | 8.368 | 0.4223 | 7.954 | 9.057 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.37 | 13.54 | 0.495 | 13.03 | 14.33 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.6425 | 0.541 | 0.2532 | 0.2609 | 0.7808 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 5.844 | 5.848 | 0.1479 | 5.691 | 6.018 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.25 | 10.3 | 0.09094 | 10.24 | 10.45 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.082 | 7.088 | 0.03459 | 7.049 | 7.141 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.627 | 6.617 | 0.1649 | 6.376 | 6.805 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 13.96 | 13.94 | 0.6529 | 13.21 | 14.64 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 19.38 | 19.07 | 1.635 | 16.83 | 21.18 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4172 | 0.461 | 0.1804 | 0.2969 | 0.7369 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 8.402 | 8.71 | 0.5695 | 8.204 | 9.555 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 10.95 | 10.89 | 0.5733 | 9.962 | 11.42 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.14 | 10.16 | 0.06865 | 10.11 | 10.28 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
