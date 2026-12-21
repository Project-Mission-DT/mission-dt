# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T091732Z
- Code: 5275d94ede069c2502952453282cd4a0c4b56013 on main
- Machine: AMD EPYC-Milan Processor, 4 logical CPUs (1 usable), Linux-6.8.0-155-generic-x86_64-with-glibc2.39
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 40 s run with one seed).
- Pass: in every trial, frame_p99_ms <= 125 and overruns = 0.
- Regression check against baseline sessions (ADR 0004): the session median of a directed metric may not exceed the 99% prediction bound of one new session, and never counts below its floor; a regression is a deviation found again in a second session of the same code.

## Trials

Evaluation trials planned 15: included 15, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| n_agents=10 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | avoid_events | 5 | 1062 | 1052 | 65.26 | 963 | 1135 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 1.241 | 1.208 | 0.1667 | 1.01 | 1.445 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 59.75 | 59.82 | 2.226 | 57.28 | 62.19 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.2 | 118.7 | 1.034 | 118.1 | 120.6 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.093 | 1.112 | 0.03886 | 1.074 | 1.164 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4023 | 4046 | 99.89 | 3936 | 4207 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.882 | 1.915 | 0.4145 | 1.407 | 2.534 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 62.32 | 61.63 | 1.762 | 59.64 | 63.35 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.6 | 122.6 | 1.699 | 121.2 | 125.1 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.127 | 2.105 | 0.09658 | 1.94 | 2.18 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.359e+04 | 1.35e+04 | 147.5 | 1.327e+04 | 1.362e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 8.179 | 8.882 | 1.773 | 7.119 | 10.96 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.59 | 62.66 | 0.3791 | 62.2 | 63.07 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 126.5 | 126.3 | 0.4812 | 125.5 | 126.6 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.299 | 4.311 | 0.08136 | 4.22 | 4.438 |

## Limits

- All declared limits hold.
