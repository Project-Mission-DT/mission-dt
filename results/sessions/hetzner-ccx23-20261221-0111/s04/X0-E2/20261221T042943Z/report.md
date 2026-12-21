# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T042943Z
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
| n_agents=10 | core | avoid_events | 5 | 1062 | 1056 | 69.72 | 963 | 1141 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 1.063 | 1.073 | 0.1059 | 0.9897 | 1.251 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 62.22 | 61.14 | 1.867 | 57.99 | 62.35 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.9 | 118.8 | 0.3778 | 118.3 | 119.3 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.038 | 1.045 | 0.03923 | 1.01 | 1.108 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4119 | 4087 | 155.3 | 3921 | 4257 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.586 | 1.597 | 0.1361 | 1.402 | 1.771 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 62.1 | 62.12 | 0.5072 | 61.36 | 62.65 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.6 | 122.9 | 2.411 | 120.7 | 125.8 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.074 | 2.042 | 0.08289 | 1.912 | 2.119 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.369e+04 | 1.363e+04 | 186.2 | 1.334e+04 | 1.383e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 7.005 | 7.33 | 0.8807 | 6.453 | 8.721 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.56 | 62.51 | 0.3044 | 62.04 | 62.88 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 126.1 | 126 | 0.3302 | 125.7 | 126.5 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.156 | 4.188 | 0.1711 | 4.026 | 4.463 |

## Limits

- All declared limits hold.
