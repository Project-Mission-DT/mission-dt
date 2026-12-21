# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T033213Z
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
| n_agents=10 | core | avoid_events | 5 | 1052 | 1070 | 49.86 | 1017 | 1138 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.9745 | 1.05 | 0.1704 | 0.9496 | 1.353 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 61.04 | 59.95 | 2.41 | 57.23 | 62.64 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.8 | 118.7 | 0.6287 | 117.9 | 119.4 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.072 | 1.035 | 0.06752 | 0.9407 | 1.1 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 3990 | 4026 | 127.4 | 3860 | 4198 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.51 | 1.63 | 0.3005 | 1.37 | 2.125 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 62.29 | 62.53 | 1.394 | 60.87 | 64.56 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.7 | 122.1 | 1.027 | 120.9 | 123.5 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.09 | 1.99 | 0.1568 | 1.79 | 2.111 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.341e+04 | 1.343e+04 | 150 | 1.324e+04 | 1.359e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 8.729 | 8.707 | 2.092 | 6.588 | 11.31 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.29 | 62.21 | 0.4249 | 61.77 | 62.84 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 126.7 | 126.4 | 0.7166 | 125.6 | 127.2 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.142 | 4.169 | 0.04479 | 4.133 | 4.222 |

## Limits

- All declared limits hold.
