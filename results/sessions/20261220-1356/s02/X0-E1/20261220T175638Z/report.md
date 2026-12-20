# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261220T175638Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.07001 | 0.07383 | 0.009664 | 0.06851 | 0.09106 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1646 | 0.1963 | 0.06588 | 0.1449 | 0.3075 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.3018 | 0.2888 | 0.06705 | 0.1867 | 0.3702 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.3396 | 0.35 | 0.02241 | 0.3254 | 0.3768 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3903 | 0.405 | 0.0684 | 0.313 | 0.4885 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.3533 | 0.3387 | 0.02415 | 0.3092 | 0.361 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1727 | 0.1687 | 0.009801 | 0.1512 | 0.1742 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.097 | 0.09709 | 0.0003242 | 0.09666 | 0.09743 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2668 | 0.276 | 0.02401 | 0.2589 | 0.3183 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3168 | 0.3321 | 0.0621 | 0.2789 | 0.4396 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.3333 | 0.3448 | 0.04068 | 0.313 | 0.4148 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5052 | 0.5013 | 0.03864 | 0.4432 | 0.5519 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4401 | 0.4398 | 0.03905 | 0.3839 | 0.4933 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2628 | 0.257 | 0.01446 | 0.2312 | 0.2648 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1593 | 0.1589 | 0.001302 | 0.1571 | 0.1603 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.3914 | 0.3866 | 0.05167 | 0.3042 | 0.4359 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.4768 | 0.5619 | 0.1712 | 0.3997 | 0.7966 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.3383 | 0.3412 | 0.02155 | 0.3196 | 0.3719 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6793 | 0.6555 | 0.1067 | 0.4756 | 0.7374 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6213 | 0.6245 | 0.0124 | 0.6118 | 0.644 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5191 | 0.5246 | 0.01304 | 0.5159 | 0.5477 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.247 | 0.25 | 0.008948 | 0.2423 | 0.2652 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.6282 | 0.6045 | 0.05115 | 0.5335 | 0.6571 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.7574 | 0.7593 | 0.04345 | 0.7151 | 0.8198 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.3071 | 0.3094 | 0.03428 | 0.2568 | 0.344 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6742 | 0.6445 | 0.1163 | 0.4489 | 0.735 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9854 | 0.983 | 0.04761 | 0.9174 | 1.051 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.962 | 0.96 | 0.02488 | 0.9233 | 0.9932 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5713 | 0.5695 | 0.008899 | 0.5557 | 0.5803 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.195 | 1.178 | 0.09014 | 1.04 | 1.287 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.348 | 1.399 | 0.09718 | 1.315 | 1.528 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.3083 | 0.3433 | 0.09761 | 0.2873 | 0.5171 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.785 | 1.666 | 0.2487 | 1.244 | 1.868 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.203 | 2.19 | 0.08716 | 2.097 | 2.31 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.32 | 2.321 | 0.03044 | 2.277 | 2.363 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.517 | 1.513 | 0.03821 | 1.456 | 1.559 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.408 | 2.317 | 0.2379 | 1.975 | 2.587 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 2.727 | 2.626 | 0.3305 | 2.18 | 3.038 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.2961 | 0.3104 | 0.0645 | 0.2461 | 0.4092 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.684 | 3.701 | 0.1217 | 3.534 | 3.859 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.428 | 5.484 | 0.1728 | 5.294 | 5.747 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.661 | 4.67 | 0.03969 | 4.619 | 4.724 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.466 | 2.475 | 0.02972 | 2.456 | 2.527 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 8.306 | 9.029 | 2.084 | 7.156 | 12.39 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.05 | 13.25 | 0.3646 | 12.97 | 13.82 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.4136 | 0.4032 | 0.05829 | 0.3151 | 0.476 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.016 | 6.053 | 0.2023 | 5.853 | 6.294 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.28 | 10.31 | 0.216 | 10.07 | 10.54 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.129 | 7.137 | 0.05469 | 7.084 | 7.229 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.856 | 6.814 | 0.1982 | 6.54 | 7.012 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 15.23 | 15.13 | 1.502 | 13.5 | 17.18 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 19.22 | 20.32 | 2.8 | 18.64 | 25.27 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.5129 | 0.4778 | 0.09891 | 0.3343 | 0.5758 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 9.332 | 9.056 | 1.173 | 7.353 | 10.26 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 11.31 | 11.08 | 0.6922 | 10.05 | 11.91 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.25 | 10.31 | 0.1191 | 10.2 | 10.47 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
