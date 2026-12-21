# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T050530Z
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
| n_agents=10 | core | avoid_events | 5 | 1062 | 1028 | 82.66 | 891 | 1106 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.6432 | 0.7239 | 0.1898 | 0.5691 | 1.007 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 57.81 | 59.29 | 2.442 | 57.45 | 62.86 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 117.9 | 117.9 | 0.09944 | 117.8 | 118 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.026 | 1.009 | 0.05319 | 0.9517 | 1.059 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4116 | 4069 | 142.8 | 3830 | 4192 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.244 | 1.277 | 0.1076 | 1.207 | 1.465 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.69 | 60.97 | 1.199 | 59.35 | 62.06 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.1 | 121.3 | 0.5972 | 120.6 | 122.2 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.29 | 2.289 | 0.05682 | 2.215 | 2.372 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.336e+04 | 1.342e+04 | 136.8 | 1.331e+04 | 1.365e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.513 | 2.671 | 0.3707 | 2.247 | 3.169 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 61.89 | 62.05 | 0.4076 | 61.69 | 62.75 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 123 | 123.1 | 0.119 | 123 | 123.3 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.75 | 4.762 | 0.04137 | 4.719 | 4.829 |

## Limits

- All declared limits hold.
