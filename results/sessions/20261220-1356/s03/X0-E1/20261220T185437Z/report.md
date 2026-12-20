# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261220T185437Z
- Code: 75388e03cc3806785c602b5d520881977bdc652d on p0-experiment-base
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 30 s run with one seed).
- A trial counts only if the core ran it to the end; failed trials are reported, never repeated silently.
- Pass: in every trial, frame_p99_ms <= 125 and overruns = 0.
- Regression check against baseline sessions (ADR 0004): the session median of a directed metric may not exceed the 95% prediction bound of one new session, and never counts below its floor.
- Run on the reference machine (decision D42), inside WSL2, pinned to one core with taskset -c 0.

## Trials

Evaluation trials planned 40: included 40, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| n_agents=1 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=1 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.07096 | 0.07108 | 0.0006587 | 0.07043 | 0.07218 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.2291 | 0.2259 | 0.02707 | 0.1879 | 0.2634 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.3211 | 0.3025 | 0.04068 | 0.2521 | 0.3408 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.3465 | 0.5244 | 0.4008 | 0.3278 | 1.241 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.385 | 0.3836 | 0.0379 | 0.3457 | 0.4337 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.3014 | 0.3174 | 0.03611 | 0.2942 | 0.3803 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1728 | 0.173 | 0.001019 | 0.1719 | 0.1741 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.09975 | 0.101 | 0.002458 | 0.09888 | 0.1042 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2915 | 0.2988 | 0.04132 | 0.267 | 0.369 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3619 | 0.3743 | 0.05112 | 0.3082 | 0.4473 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.3471 | 0.3488 | 0.007764 | 0.341 | 0.3609 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5405 | 0.5286 | 0.06259 | 0.4478 | 0.5968 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4108 | 0.4156 | 0.03596 | 0.3667 | 0.4582 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2704 | 0.2739 | 0.01258 | 0.2649 | 0.2955 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1544 | 0.1553 | 0.003345 | 0.1522 | 0.1593 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.3745 | 0.3885 | 0.03305 | 0.3551 | 0.4389 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.4697 | 0.5222 | 0.1523 | 0.3847 | 0.7165 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.3496 | 0.3564 | 0.02145 | 0.3345 | 0.3904 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6359 | 0.6495 | 0.0386 | 0.6149 | 0.7117 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6557 | 0.6423 | 0.04035 | 0.5825 | 0.6845 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.546 | 0.5347 | 0.02207 | 0.5096 | 0.557 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2451 | 0.2579 | 0.03237 | 0.2387 | 0.3156 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5613 | 0.623 | 0.1328 | 0.5188 | 0.8343 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.7234 | 0.8268 | 0.2499 | 0.6754 | 1.269 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.356 | 0.357 | 0.01549 | 0.3427 | 0.38 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7291 | 0.7572 | 0.2187 | 0.582 | 1.125 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9885 | 1.045 | 0.1338 | 0.9441 | 1.27 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9663 | 0.9887 | 0.05076 | 0.9547 | 1.077 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5663 | 0.5718 | 0.01303 | 0.5572 | 0.5907 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.011 | 1.077 | 0.1228 | 0.9696 | 1.254 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.259 | 1.3 | 0.134 | 1.15 | 1.493 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.3192 | 0.3248 | 0.02763 | 0.2985 | 0.3716 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.747 | 1.766 | 0.08739 | 1.658 | 1.899 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.175 | 2.192 | 0.1009 | 2.071 | 2.349 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.283 | 2.295 | 0.03633 | 2.251 | 2.343 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.567 | 1.55 | 0.0571 | 1.491 | 1.629 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.554 | 2.661 | 0.3365 | 2.27 | 3.038 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 3.121 | 3.074 | 0.4071 | 2.413 | 3.463 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3232 | 0.3423 | 0.08303 | 0.2472 | 0.4482 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.772 | 3.749 | 0.1197 | 3.543 | 3.837 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.36 | 5.417 | 0.1735 | 5.282 | 5.709 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.686 | 4.74 | 0.1687 | 4.586 | 4.988 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.506 | 2.515 | 0.04177 | 2.475 | 2.581 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 8.175 | 8.597 | 3.421 | 3.784 | 13.32 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.32 | 14.05 | 1.521 | 13.05 | 16.7 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.3545 | 0.3759 | 0.1001 | 0.2816 | 0.536 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.143 | 5.99 | 0.3489 | 5.383 | 6.252 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.02 | 10.1 | 0.4374 | 9.564 | 10.74 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.307 | 7.314 | 0.05467 | 7.25 | 7.39 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.83 | 6.818 | 0.2828 | 6.4 | 7.159 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 15.54 | 15.42 | 0.8399 | 14.39 | 16.51 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 18.92 | 18.85 | 1.303 | 17.64 | 20.86 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4347 | 0.4181 | 0.111 | 0.2571 | 0.5541 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 9.177 | 8.809 | 1.23 | 6.735 | 9.807 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 10.39 | 10.66 | 0.9474 | 9.59 | 11.92 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.32 | 10.36 | 0.1248 | 10.23 | 10.53 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
