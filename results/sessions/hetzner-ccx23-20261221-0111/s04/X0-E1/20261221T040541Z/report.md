# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T040541Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.1782 | 0.1777 | 0.01034 | 0.1616 | 0.189 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.2523 | 0.2913 | 0.07662 | 0.2392 | 0.421 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.3685 | 0.3781 | 0.1108 | 0.2652 | 0.5181 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.1857 | 0.42 | 0.5773 | 0.1348 | 1.452 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6256 | 0.6183 | 0.08446 | 0.5209 | 0.7355 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.5379 | 0.5469 | 0.08766 | 0.4609 | 0.6726 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.3221 | 0.3123 | 0.02819 | 0.277 | 0.3418 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.2053 | 0.1999 | 0.02759 | 0.1575 | 0.2314 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.3674 | 0.3448 | 0.07553 | 0.25 | 0.4306 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.5932 | 0.586 | 0.2054 | 0.2525 | 0.7863 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.1569 | 0.1526 | 0.04392 | 0.1006 | 0.2044 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5684 | 0.5781 | 0.08004 | 0.5031 | 0.6897 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.6044 | 0.6542 | 0.1051 | 0.5364 | 0.7739 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.4082 | 0.4109 | 0.03569 | 0.377 | 0.4674 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.2629 | 0.2584 | 0.01279 | 0.2379 | 0.2717 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.8092 | 0.7975 | 0.06258 | 0.7302 | 0.8826 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.9682 | 1.227 | 0.6629 | 0.7477 | 2.351 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.204 | 0.3407 | 0.2351 | 0.1244 | 0.6623 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5589 | 0.5692 | 0.09924 | 0.4408 | 0.6804 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.9894 | 0.9617 | 0.06848 | 0.8402 | 1.005 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.6327 | 0.6383 | 0.02058 | 0.6188 | 0.6732 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.3636 | 0.3482 | 0.03284 | 0.2989 | 0.3815 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.9352 | 0.9311 | 0.05148 | 0.8703 | 0.9943 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 1.404 | 1.53 | 0.3878 | 1.232 | 2.197 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.168 | 0.5243 | 0.541 | 0.1349 | 1.325 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6166 | 0.5718 | 0.07808 | 0.4718 | 0.648 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 1.134 | 1.151 | 0.06935 | 1.069 | 1.241 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9291 | 0.9484 | 0.03828 | 0.9131 | 0.9935 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.6871 | 0.6785 | 0.04276 | 0.6269 | 0.7259 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.515 | 1.831 | 0.5656 | 1.496 | 2.813 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 2.047 | 2.344 | 0.6627 | 1.655 | 3.325 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.3034 | 0.3531 | 0.1855 | 0.1309 | 0.617 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 2.037 | 2.056 | 0.3064 | 1.684 | 2.371 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.446 | 2.432 | 0.1602 | 2.167 | 2.583 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.042 | 2.007 | 0.06873 | 1.906 | 2.07 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.761 | 1.758 | 0.06456 | 1.671 | 1.835 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 7.405 | 7.237 | 0.4196 | 6.707 | 7.663 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 8.994 | 8.78 | 1.299 | 7.291 | 10.54 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3085 | 0.3365 | 0.06574 | 0.2759 | 0.4238 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 2.404 | 2.43 | 0.1952 | 2.272 | 2.761 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 4.982 | 5.161 | 0.3647 | 4.835 | 5.721 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 3.967 | 3.965 | 0.06852 | 3.87 | 4.056 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 5.968 | 5.982 | 0.07756 | 5.888 | 6.087 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 11.34 | 11.47 | 0.2987 | 11.19 | 11.91 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 22.21 | 20.53 | 7.7 | 11.88 | 28.4 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.4135 | 0.4657 | 0.2326 | 0.1837 | 0.8149 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 5.839 | 5.802 | 0.5418 | 5.127 | 6.332 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 9.325 | 9.069 | 0.7673 | 7.795 | 9.717 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 5.996 | 6.057 | 0.1566 | 5.902 | 6.226 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0.2 | 0.4472 | 0 | 1 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 4.449 | 4.649 | 0.4076 | 4.248 | 5.183 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 16.18 | 17.31 | 3.835 | 13.61 | 23.45 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 23.14 | 57.29 | 78.55 | 20.45 | 197.8 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.2557 | 0.2657 | 0.08147 | 0.187 | 0.384 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 6.909 | 6.757 | 0.3875 | 6.075 | 7.011 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 14.43 | 14.43 | 0.4884 | 13.93 | 15.05 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 8.271 | 8.301 | 0.2272 | 8.046 | 8.661 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0.08917 | 0.1994 | 0 | 0.4459 |

## Limits

- FAIL: trial 32 (seed 4, core, {"n_agents": 100}): overruns = 1, required <= 0
