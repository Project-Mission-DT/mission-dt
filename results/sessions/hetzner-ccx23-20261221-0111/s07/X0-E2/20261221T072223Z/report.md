# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T072223Z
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
| n_agents=10 | core | avoid_events | 5 | 1053 | 1068 | 39.73 | 1038 | 1138 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 1.17 | 1.204 | 0.0781 | 1.116 | 1.304 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 61.9 | 61.32 | 2.248 | 57.82 | 63.83 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.7 | 119.4 | 1.703 | 118.4 | 122.5 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.174 | 1.162 | 0.05622 | 1.067 | 1.209 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 3912 | 4002 | 183.8 | 3860 | 4316 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.822 | 1.819 | 0.1476 | 1.676 | 2.044 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 62.03 | 62.58 | 1.463 | 61.3 | 64.7 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.7 | 122.7 | 1.6 | 121.4 | 124.7 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.175 | 2.182 | 0.09796 | 2.061 | 2.318 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.364e+04 | 1.356e+04 | 128 | 1.34e+04 | 1.367e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 9.255 | 8.649 | 1.021 | 7.098 | 9.456 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 63.14 | 63.08 | 0.3931 | 62.45 | 63.53 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 125.4 | 125.6 | 0.415 | 125.1 | 126.2 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.527 | 4.486 | 0.2328 | 4.171 | 4.75 |

## Limits

- All declared limits hold.
