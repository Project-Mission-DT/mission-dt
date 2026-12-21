# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T050318Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.1754 | 0.1742 | 0.0122 | 0.1569 | 0.1895 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.2719 | 0.2659 | 0.02039 | 0.2392 | 0.2923 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.3488 | 0.3888 | 0.1181 | 0.3004 | 0.5966 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.1948 | 0.386 | 0.4593 | 0.1353 | 1.206 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6099 | 0.6017 | 0.03387 | 0.5586 | 0.6378 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.5188 | 0.5836 | 0.1019 | 0.4928 | 0.7019 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.2879 | 0.2874 | 0.00883 | 0.2742 | 0.2988 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.1998 | 0.1891 | 0.02926 | 0.1533 | 0.2262 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2859 | 0.3377 | 0.09399 | 0.2527 | 0.4798 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.6599 | 0.7257 | 0.505 | 0.2593 | 1.475 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.2955 | 0.499 | 0.5598 | 0.1459 | 1.494 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6204 | 0.6167 | 0.06736 | 0.5486 | 0.7191 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.5989 | 0.6422 | 0.1147 | 0.5028 | 0.7946 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.4043 | 0.3975 | 0.03297 | 0.3461 | 0.4358 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.2528 | 0.2515 | 0.02767 | 0.2076 | 0.2814 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.7851 | 0.7576 | 0.09575 | 0.6565 | 0.8794 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.8182 | 1.125 | 0.7179 | 0.7045 | 2.404 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.1749 | 0.3096 | 0.2196 | 0.1196 | 0.6241 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6435 | 0.6696 | 0.1231 | 0.5028 | 0.8111 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.8838 | 0.8975 | 0.1477 | 0.7188 | 1.091 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.6281 | 0.6378 | 0.06047 | 0.5624 | 0.729 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.3722 | 0.3761 | 0.03431 | 0.3237 | 0.4113 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.9624 | 1.131 | 0.3029 | 0.8576 | 1.519 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 1.651 | 1.96 | 1.143 | 1.091 | 3.962 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.2704 | 0.2629 | 0.143 | 0.09895 | 0.4182 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6626 | 1.35 | 1.504 | 0.4916 | 4.025 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 1.271 | 1.552 | 0.5103 | 1.16 | 2.332 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.026 | 1.024 | 0.08487 | 0.9269 | 1.138 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.7031 | 0.6918 | 0.04837 | 0.6108 | 0.7406 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.767 | 1.738 | 0.2555 | 1.467 | 2.03 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 2.305 | 2.532 | 0.7293 | 2.016 | 3.807 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.5452 | 0.461 | 0.1663 | 0.2032 | 0.609 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 2.075 | 2.048 | 0.7163 | 0.984 | 2.775 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.698 | 2.648 | 0.253 | 2.222 | 2.897 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.101 | 2.054 | 0.08408 | 1.924 | 2.117 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.766 | 1.789 | 0.1077 | 1.682 | 1.915 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 6.544 | 6.667 | 0.4314 | 6.201 | 7.271 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 9.075 | 9.869 | 2.588 | 6.623 | 13.54 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3924 | 0.386 | 0.1291 | 0.1941 | 0.5262 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 2.6 | 2.681 | 0.4566 | 2.236 | 3.443 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.198 | 5.525 | 0.7058 | 4.945 | 6.647 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.08 | 4.043 | 0.1046 | 3.914 | 4.166 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 6.369 | 6.383 | 0.3956 | 6 | 6.996 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 12.14 | 12.16 | 0.4683 | 11.5 | 12.78 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.76 | 18.83 | 8.688 | 12.64 | 32.41 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.6138 | 0.535 | 0.2162 | 0.2949 | 0.8135 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.089 | 6.156 | 0.6114 | 5.283 | 6.843 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 9.125 | 9.257 | 0.5856 | 8.686 | 10.05 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 6.132 | 6.151 | 0.1316 | 6.04 | 6.365 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 4.503 | 5.602 | 1.628 | 4.274 | 7.441 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 18.44 | 18.63 | 2.071 | 16.37 | 21.9 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 25.82 | 25.53 | 0.9858 | 24.29 | 26.51 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4132 | 0.5647 | 0.4188 | 0.1936 | 1.147 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 7.796 | 7.849 | 0.2324 | 7.587 | 8.225 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 15.48 | 15.15 | 0.6675 | 14.14 | 15.72 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 8.481 | 8.438 | 0.166 | 8.225 | 8.646 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
