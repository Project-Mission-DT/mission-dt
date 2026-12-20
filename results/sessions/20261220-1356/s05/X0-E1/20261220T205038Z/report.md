# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261220T205038Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.06918 | 0.07004 | 0.001513 | 0.06895 | 0.07255 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.2147 | 0.2067 | 0.04654 | 0.1445 | 0.272 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2698 | 0.25 | 0.06541 | 0.169 | 0.3169 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.2932 | 0.2885 | 0.02431 | 0.252 | 0.3179 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3839 | 0.3805 | 0.01877 | 0.3531 | 0.4051 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.3102 | 0.3164 | 0.02591 | 0.2921 | 0.355 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1717 | 0.1585 | 0.02003 | 0.1361 | 0.1745 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.09707 | 0.09723 | 0.0011 | 0.0964 | 0.09911 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.267 | 0.234 | 0.05474 | 0.1601 | 0.279 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3125 | 0.308 | 0.02494 | 0.277 | 0.3414 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.3165 | 0.4505 | 0.3106 | 0.2908 | 1.006 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.519 | 0.5285 | 0.03053 | 0.4964 | 0.5703 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4232 | 0.428 | 0.01247 | 0.4175 | 0.4494 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.261 | 0.255 | 0.01525 | 0.2278 | 0.2638 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1578 | 0.1577 | 0.00137 | 0.1554 | 0.1591 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.4101 | 0.4106 | 0.03549 | 0.3769 | 0.465 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.5109 | 0.5242 | 0.05728 | 0.4664 | 0.6203 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.2975 | 0.292 | 0.01242 | 0.2711 | 0.3019 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7031 | 0.6361 | 0.1366 | 0.4869 | 0.7741 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6247 | 0.6135 | 0.03651 | 0.5608 | 0.653 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5198 | 0.5288 | 0.01994 | 0.5113 | 0.5506 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2453 | 0.2483 | 0.00536 | 0.2444 | 0.2571 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5142 | 0.5382 | 0.05063 | 0.492 | 0.6177 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.731 | 0.7594 | 0.05945 | 0.702 | 0.829 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.2885 | 0.292 | 0.01284 | 0.2814 | 0.314 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6053 | 0.6223 | 0.0738 | 0.5553 | 0.7489 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9737 | 0.9948 | 0.07636 | 0.9315 | 1.121 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9612 | 0.9612 | 0.00484 | 0.956 | 0.9687 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5876 | 0.5838 | 0.01703 | 0.5626 | 0.6001 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.225 | 1.133 | 0.1729 | 0.9119 | 1.311 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.283 | 1.342 | 0.2299 | 1.03 | 1.605 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.2717 | 0.3118 | 0.08231 | 0.2706 | 0.4586 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.593 | 1.609 | 0.04899 | 1.554 | 1.672 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.18 | 2.17 | 0.02836 | 2.119 | 2.186 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.269 | 2.279 | 0.0292 | 2.249 | 2.325 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.538 | 1.524 | 0.05336 | 1.434 | 1.576 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.344 | 2.301 | 0.2073 | 2.079 | 2.535 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 2.867 | 2.889 | 0.2452 | 2.606 | 3.265 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3422 | 0.3538 | 0.06507 | 0.2782 | 0.45 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.574 | 3.592 | 0.2202 | 3.337 | 3.922 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.37 | 5.411 | 0.1733 | 5.252 | 5.69 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.662 | 4.667 | 0.03046 | 4.629 | 4.698 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.515 | 2.518 | 0.04728 | 2.475 | 2.595 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 8.593 | 9.288 | 1.757 | 8.21 | 12.41 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.46 | 13.75 | 0.6828 | 13.17 | 14.86 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.5041 | 0.512 | 0.1749 | 0.3138 | 0.6905 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 5.879 | 5.965 | 0.2069 | 5.728 | 6.233 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.09 | 10.14 | 0.199 | 9.892 | 10.41 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.177 | 7.167 | 0.06519 | 7.083 | 7.231 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.574 | 6.661 | 0.3334 | 6.271 | 7.101 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 13.98 | 13.94 | 1.086 | 12.29 | 15.35 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 18.09 | 17.92 | 1.906 | 14.97 | 19.79 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4697 | 0.4833 | 0.09708 | 0.3468 | 0.6069 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 8.849 | 8.972 | 0.402 | 8.607 | 9.61 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 11.44 | 11.17 | 0.3941 | 10.61 | 11.46 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.16 | 10.16 | 0.05992 | 10.09 | 10.25 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
