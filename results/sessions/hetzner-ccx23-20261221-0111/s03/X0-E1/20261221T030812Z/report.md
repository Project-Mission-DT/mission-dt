# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T030812Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.1553 | 0.1525 | 0.02791 | 0.1252 | 0.1933 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.2552 | 0.2518 | 0.02562 | 0.2142 | 0.286 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.3056 | 0.8545 | 1.203 | 0.2275 | 3.001 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.2946 | 0.5434 | 0.6637 | 0.1699 | 1.725 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5934 | 0.6084 | 0.0707 | 0.524 | 0.7005 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.5109 | 0.5418 | 0.09661 | 0.4194 | 0.6614 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.276 | 0.2751 | 0.01806 | 0.2537 | 0.3019 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.1765 | 0.1771 | 0.02829 | 0.1372 | 0.211 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2973 | 0.2908 | 0.02763 | 0.2448 | 0.3175 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.7113 | 0.752 | 0.1985 | 0.583 | 1.094 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.6644 | 0.686 | 0.515 | 0.1799 | 1.467 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5903 | 0.58 | 0.06604 | 0.5097 | 0.6492 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.5958 | 0.6017 | 0.07155 | 0.5152 | 0.7074 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.3655 | 0.3705 | 0.04815 | 0.299 | 0.4196 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.2372 | 0.2294 | 0.03796 | 0.1859 | 0.2837 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.6988 | 0.6969 | 0.05294 | 0.6281 | 0.7703 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.7552 | 0.851 | 0.2765 | 0.6366 | 1.334 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.1765 | 0.5061 | 0.7705 | 0.1099 | 1.883 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5023 | 0.5705 | 0.1481 | 0.4447 | 0.7622 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.8805 | 0.8637 | 0.1426 | 0.721 | 1.082 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.6155 | 0.5908 | 0.06937 | 0.5118 | 0.6727 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.3283 | 0.3209 | 0.034 | 0.2848 | 0.3591 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.9966 | 1.043 | 0.2311 | 0.8823 | 1.444 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 1.409 | 1.37 | 0.1543 | 1.156 | 1.565 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.1763 | 0.2577 | 0.1342 | 0.1491 | 0.4489 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6328 | 1.325 | 1.639 | 0.4804 | 4.254 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 1.155 | 1.573 | 0.9758 | 1.077 | 3.317 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9278 | 0.9255 | 0.03452 | 0.8766 | 0.9647 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.627 | 0.6349 | 0.04486 | 0.5708 | 0.6837 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.759 | 2.123 | 0.6246 | 1.632 | 3.027 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 3.063 | 2.737 | 0.853 | 1.787 | 3.803 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.4486 | 0.5126 | 0.2951 | 0.2398 | 0.9416 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.79 | 1.947 | 0.3361 | 1.58 | 2.323 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.517 | 2.411 | 0.2775 | 2.033 | 2.67 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 1.97 | 1.966 | 0.09191 | 1.853 | 2.074 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.701 | 1.653 | 0.07546 | 1.553 | 1.712 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 6.83 | 6.752 | 0.2729 | 6.458 | 7.035 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 7.284 | 7.278 | 0.5561 | 6.511 | 7.898 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.2428 | 0.319 | 0.1973 | 0.1713 | 0.6531 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 2.686 | 2.535 | 0.2774 | 2.158 | 2.776 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 4.774 | 5.006 | 0.4548 | 4.608 | 5.536 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 3.915 | 3.917 | 0.1102 | 3.757 | 4.055 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 6.144 | 5.861 | 0.4795 | 5.208 | 6.238 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 11.8 | 11.57 | 0.9529 | 10.09 | 12.37 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 26.14 | 22.86 | 6.94 | 10.64 | 27.16 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.6245 | 0.7466 | 0.4294 | 0.2582 | 1.242 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 5.832 | 5.434 | 0.8625 | 4.039 | 6.215 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 8.625 | 8.822 | 1.097 | 7.872 | 10.66 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 5.907 | 5.926 | 0.1449 | 5.787 | 6.095 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0.003334 | 0.007454 | 0 | 0.01667 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 4.3 | 4.268 | 0.2096 | 3.967 | 4.474 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 13.68 | 14.65 | 2.475 | 11.64 | 17.22 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 20.79 | 21.12 | 1.979 | 18.33 | 23.11 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4832 | 0.4285 | 0.1956 | 0.2146 | 0.6864 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 6.196 | 6.424 | 0.767 | 5.604 | 7.296 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 14.12 | 14.18 | 0.4028 | 13.59 | 14.65 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 8.114 | 8.116 | 0.2333 | 7.813 | 8.416 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
