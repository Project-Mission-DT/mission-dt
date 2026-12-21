# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T024522Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.0661 | 0.06624 | 0.0008355 | 0.0653 | 0.0671 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1876 | 0.1825 | 0.02329 | 0.1434 | 0.2041 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2034 | 0.2414 | 0.06861 | 0.1844 | 0.3475 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.2483 | 0.2482 | 0.0009721 | 0.2474 | 0.2497 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.2911 | 0.3062 | 0.042 | 0.2744 | 0.38 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.2804 | 0.2787 | 0.006606 | 0.2689 | 0.2854 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1662 | 0.1592 | 0.01567 | 0.1312 | 0.1672 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.0933 | 0.09328 | 0.0005532 | 0.0926 | 0.0941 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.258 | 0.2455 | 0.023 | 0.2199 | 0.2672 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.2955 | 0.3353 | 0.1126 | 0.2586 | 0.5346 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.2506 | 0.3005 | 0.1126 | 0.248 | 0.502 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5167 | 0.4865 | 0.06443 | 0.4003 | 0.5555 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4184 | 0.4064 | 0.05473 | 0.3409 | 0.4797 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2553 | 0.2556 | 0.0004637 | 0.2552 | 0.2562 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0.08368 | 0.1871 | 0 | 0.4184 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1478 | 0.152 | 0.008103 | 0.1471 | 0.1662 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.3721 | 0.3774 | 0.02018 | 0.3556 | 0.404 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.3955 | 0.4498 | 0.1198 | 0.3768 | 0.6611 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.2499 | 0.2553 | 0.009992 | 0.2479 | 0.2709 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5226 | 0.539 | 0.0627 | 0.4733 | 0.6137 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.5863 | 0.5875 | 0.02913 | 0.5522 | 0.6249 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5023 | 0.5049 | 0.02264 | 0.4746 | 0.538 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2335 | 0.2379 | 0.009313 | 0.2313 | 0.2536 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5269 | 0.5479 | 0.06684 | 0.4811 | 0.6582 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.7254 | 0.7119 | 0.08999 | 0.597 | 0.8378 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.2501 | 0.2507 | 0.003929 | 0.2457 | 0.2558 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5467 | 0.5752 | 0.05196 | 0.5414 | 0.6642 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9274 | 0.9251 | 0.028 | 0.8857 | 0.9623 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9464 | 0.9355 | 0.02447 | 0.9094 | 0.9635 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5496 | 0.5581 | 0.01959 | 0.5451 | 0.5926 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.011 | 1.008 | 0.1576 | 0.7756 | 1.209 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.339 | 1.283 | 0.1819 | 1.089 | 1.501 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.2832 | 0.3168 | 0.07635 | 0.2489 | 0.4428 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.541 | 1.596 | 0.1532 | 1.485 | 1.866 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.156 | 2.153 | 0.04685 | 2.076 | 2.191 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.235 | 2.224 | 0.04638 | 2.16 | 2.284 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.488 | 1.476 | 0.05748 | 1.413 | 1.548 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.411 | 2.188 | 0.3349 | 1.761 | 2.447 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 2.821 | 2.676 | 0.3475 | 2.171 | 3.067 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3343 | 0.3875 | 0.1012 | 0.2996 | 0.5271 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.525 | 3.518 | 0.1764 | 3.367 | 3.799 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.453 | 5.407 | 0.09459 | 5.306 | 5.508 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.561 | 4.546 | 0.04812 | 4.495 | 4.603 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.473 | 2.484 | 0.0424 | 2.445 | 2.557 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 7.901 | 7.818 | 0.6323 | 7.158 | 8.494 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.2 | 13.52 | 0.8275 | 12.74 | 14.71 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.5626 | 0.5096 | 0.1838 | 0.277 | 0.7459 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 5.81 | 5.89 | 0.2032 | 5.665 | 6.149 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 9.88 | 9.912 | 0.1595 | 9.789 | 10.19 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.08 | 7.046 | 0.06495 | 6.944 | 7.101 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 7.145 | 7.318 | 0.3566 | 6.939 | 7.755 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 15.12 | 15.68 | 1.588 | 14.37 | 18.37 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 18.91 | 18.39 | 0.9666 | 16.9 | 19.13 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4129 | 0.4173 | 0.1051 | 0.3249 | 0.585 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 8.61 | 8.716 | 0.2704 | 8.507 | 9.152 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 10.04 | 10.06 | 0.381 | 9.581 | 10.64 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 9.963 | 9.966 | 0.05766 | 9.907 | 10.05 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
