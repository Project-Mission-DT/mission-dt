# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261220T195237Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.0723 | 0.07174 | 0.001262 | 0.07019 | 0.07321 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1962 | 0.2037 | 0.02287 | 0.1849 | 0.2436 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2442 | 0.2738 | 0.08617 | 0.1894 | 0.409 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.3794 | 0.3609 | 0.05173 | 0.2719 | 0.3965 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3653 | 0.4009 | 0.07065 | 0.3326 | 0.4795 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.3006 | 0.3048 | 0.03525 | 0.2673 | 0.3586 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1734 | 0.1671 | 0.01445 | 0.1413 | 0.1747 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.09866 | 0.1004 | 0.002939 | 0.09808 | 0.1051 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2976 | 0.2914 | 0.02535 | 0.2636 | 0.3239 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3525 | 0.346 | 0.03876 | 0.296 | 0.3913 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.3559 | 0.3553 | 0.006064 | 0.3454 | 0.3615 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5062 | 0.5033 | 0.01963 | 0.4745 | 0.5214 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4067 | 0.4182 | 0.0324 | 0.3777 | 0.4535 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2671 | 0.2672 | 0.02443 | 0.2311 | 0.2985 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1581 | 0.158 | 0.001814 | 0.1558 | 0.1605 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.4579 | 0.4408 | 0.03792 | 0.3732 | 0.461 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.5488 | 0.5563 | 0.0668 | 0.4951 | 0.6579 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.3669 | 0.3677 | 0.02404 | 0.3333 | 0.4006 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7021 | 0.6953 | 0.07982 | 0.5801 | 0.7923 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6342 | 0.638 | 0.01778 | 0.6235 | 0.6683 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5139 | 0.5097 | 0.01463 | 0.4842 | 0.5213 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2525 | 0.2532 | 0.007247 | 0.2456 | 0.2648 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5715 | 0.5689 | 0.02215 | 0.5334 | 0.5935 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.7636 | 0.7893 | 0.07534 | 0.7256 | 0.9119 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.378 | 0.3833 | 0.04379 | 0.3379 | 0.4524 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.649 | 0.6466 | 0.09331 | 0.5615 | 0.7923 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9718 | 0.9776 | 0.02794 | 0.9401 | 1.009 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9678 | 0.9745 | 0.01922 | 0.9545 | 0.9964 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.576 | 0.5757 | 0.006865 | 0.5682 | 0.585 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.282 | 1.232 | 0.1728 | 0.931 | 1.375 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.432 | 1.345 | 0.2225 | 0.9598 | 1.498 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.3753 | 0.3727 | 0.09178 | 0.2503 | 0.4943 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.721 | 1.67 | 0.3027 | 1.162 | 1.9 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.28 | 2.251 | 0.08845 | 2.154 | 2.367 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.289 | 2.278 | 0.06115 | 2.184 | 2.331 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.548 | 1.559 | 0.03607 | 1.511 | 1.603 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.411 | 2.446 | 0.2303 | 2.173 | 2.789 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 2.888 | 2.974 | 0.5287 | 2.446 | 3.648 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3182 | 0.3452 | 0.06558 | 0.2929 | 0.4574 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.792 | 3.698 | 0.2522 | 3.293 | 3.919 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.615 | 5.591 | 0.1803 | 5.399 | 5.77 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.673 | 4.687 | 0.08109 | 4.597 | 4.772 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.527 | 2.53 | 0.02098 | 2.507 | 2.563 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 9.732 | 9.154 | 1.069 | 7.985 | 10.22 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.37 | 13.88 | 1.17 | 12.83 | 15.79 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.4002 | 0.4653 | 0.1735 | 0.2804 | 0.7048 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.081 | 6.102 | 0.1043 | 5.986 | 6.269 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.38 | 10.4 | 0.2414 | 10.12 | 10.77 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.258 | 7.258 | 0.03776 | 7.205 | 7.308 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.345 | 6.42 | 0.2689 | 6.073 | 6.724 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 14.03 | 14.26 | 1.04 | 13.02 | 15.79 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 18.08 | 18.08 | 1.147 | 16.95 | 19.67 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.508 | 0.5125 | 0.08476 | 0.4275 | 0.6398 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 9.347 | 9.378 | 0.7032 | 8.594 | 10.47 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 11.44 | 11.66 | 0.5833 | 11.13 | 12.54 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.26 | 10.25 | 0.03544 | 10.2 | 10.29 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
