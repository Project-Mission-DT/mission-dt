# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T014718Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.0662 | 0.06778 | 0.003263 | 0.0654 | 0.0734 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1912 | 0.1886 | 0.005348 | 0.1829 | 0.1944 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2397 | 0.2428 | 0.04164 | 0.197 | 0.2996 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.2511 | 0.2634 | 0.01964 | 0.2484 | 0.2919 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3476 | 0.3454 | 0.0478 | 0.284 | 0.4139 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.2751 | 0.2822 | 0.01631 | 0.2692 | 0.3073 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1668 | 0.1681 | 0.004286 | 0.1646 | 0.175 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.0936 | 0.09446 | 0.00181 | 0.0928 | 0.09728 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2743 | 0.2847 | 0.05183 | 0.2235 | 0.3524 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3735 | 0.3708 | 0.07915 | 0.3001 | 0.4951 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.2796 | 0.2756 | 0.01609 | 0.2552 | 0.2935 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.4735 | 0.4755 | 0.02838 | 0.4349 | 0.5076 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4144 | 0.3999 | 0.03086 | 0.3552 | 0.4294 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2584 | 0.2601 | 0.00359 | 0.2565 | 0.2657 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0.08351 | 0.1867 | 0 | 0.4175 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1508 | 0.156 | 0.01143 | 0.1493 | 0.1762 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.3871 | 0.4072 | 0.0434 | 0.3707 | 0.4723 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.4784 | 0.4846 | 0.1039 | 0.3772 | 0.6028 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.2536 | 0.2618 | 0.02278 | 0.2461 | 0.3021 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6442 | 0.6756 | 0.1399 | 0.5524 | 0.9036 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6928 | 0.6637 | 0.06683 | 0.5772 | 0.7358 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5076 | 0.5216 | 0.02509 | 0.5053 | 0.564 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.241 | 0.2449 | 0.01205 | 0.2368 | 0.2658 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5623 | 0.5654 | 0.05885 | 0.4886 | 0.6355 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.7874 | 0.7881 | 0.1059 | 0.6678 | 0.9407 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.2591 | 0.2581 | 0.01026 | 0.242 | 0.2672 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5779 | 0.5734 | 0.07869 | 0.4637 | 0.6769 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9956 | 1.007 | 0.06787 | 0.9198 | 1.093 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9532 | 0.9264 | 0.03941 | 0.8823 | 0.9571 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5668 | 0.5802 | 0.03262 | 0.559 | 0.6374 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.086 | 1.053 | 0.08633 | 0.9373 | 1.158 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.2 | 1.176 | 0.1007 | 1.01 | 1.285 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.281 | 0.3244 | 0.1016 | 0.2496 | 0.495 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.573 | 1.493 | 0.2721 | 1.046 | 1.765 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.106 | 2.143 | 0.1171 | 2.043 | 2.345 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.243 | 2.279 | 0.08732 | 2.205 | 2.427 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.533 | 1.523 | 0.02165 | 1.486 | 1.538 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.554 | 2.807 | 0.8847 | 1.804 | 4.078 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 3.157 | 3.274 | 0.6738 | 2.71 | 4.339 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.324 | 0.3309 | 0.07506 | 0.2607 | 0.4542 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.634 | 3.625 | 0.2045 | 3.444 | 3.948 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.295 | 5.33 | 0.1927 | 5.088 | 5.606 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.579 | 4.601 | 0.06908 | 4.542 | 4.721 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.479 | 2.488 | 0.02672 | 2.457 | 2.529 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 6.863 | 6.068 | 1.882 | 3.182 | 7.921 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.1 | 13.25 | 0.2331 | 13.08 | 13.6 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.3782 | 0.4336 | 0.1855 | 0.2976 | 0.7488 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 5.756 | 5.778 | 0.1212 | 5.632 | 5.964 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 9.807 | 9.801 | 0.07698 | 9.691 | 9.894 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.139 | 7.152 | 0.05751 | 7.076 | 7.221 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.714 | 6.948 | 0.4201 | 6.547 | 7.526 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 15.09 | 15.16 | 1.535 | 13.66 | 17.03 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 18.09 | 18.11 | 1.229 | 16.82 | 19.85 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.3883 | 0.3814 | 0.08662 | 0.2624 | 0.4985 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 8.484 | 8.597 | 0.3536 | 8.231 | 9.169 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 11.02 | 11.13 | 0.4068 | 10.64 | 11.75 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.12 | 10.12 | 0.07652 | 10.02 | 10.21 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
