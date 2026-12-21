# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T040725Z
- Code: 5275d94ede069c2502952453282cd4a0c4b56013 on main
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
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
| n_agents=10 | core | avoid_events | 5 | 1050 | 1040 | 20.86 | 1017 | 1062 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.652 | 0.6953 | 0.1374 | 0.5586 | 0.9245 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 58.31 | 58.68 | 1.708 | 57.16 | 61.57 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118 | 118 | 0.1933 | 117.8 | 118.3 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9901 | 1.017 | 0.05724 | 0.9562 | 1.086 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4008 | 4007 | 220.8 | 3696 | 4261 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.338 | 1.227 | 0.2381 | 0.8878 | 1.477 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 62.01 | 61.4 | 1.38 | 58.93 | 62.08 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.3 | 121.2 | 0.2806 | 120.7 | 121.5 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.318 | 2.335 | 0.05744 | 2.266 | 2.421 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.359e+04 | 1.356e+04 | 74.96 | 1.343e+04 | 1.363e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 3.72 | 3.764 | 0.9178 | 2.923 | 5.231 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 61.99 | 61.88 | 0.69 | 60.84 | 62.55 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 122.9 | 122.9 | 0.3924 | 122.5 | 123.5 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.754 | 4.769 | 0.05079 | 4.728 | 4.853 |

## Limits

- All declared limits hold.
