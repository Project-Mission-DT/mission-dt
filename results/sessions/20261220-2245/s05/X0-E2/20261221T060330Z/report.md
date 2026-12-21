# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T060330Z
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
| n_agents=10 | core | avoid_events | 5 | 1015 | 997.8 | 71.11 | 891 | 1080 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.7571 | 0.7618 | 0.2333 | 0.5612 | 1.138 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 57.74 | 59.02 | 2.049 | 57.17 | 61.58 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 117.9 | 117.9 | 0.119 | 117.7 | 118 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9856 | 1.004 | 0.05945 | 0.9525 | 1.099 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4166 | 4142 | 112.7 | 3966 | 4276 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.254 | 1.324 | 0.1676 | 1.203 | 1.606 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.24 | 61 | 0.9967 | 59.52 | 61.91 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.3 | 121.2 | 0.3908 | 120.7 | 121.6 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.344 | 2.357 | 0.06944 | 2.292 | 2.471 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.359e+04 | 1.351e+04 | 239.5 | 1.31e+04 | 1.369e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.567 | 2.629 | 0.4145 | 2.21 | 3.176 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 61.93 | 62.05 | 0.5263 | 61.42 | 62.62 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 123 | 123.2 | 0.2421 | 123 | 123.5 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.778 | 4.796 | 0.05406 | 4.738 | 4.871 |

## Limits

- All declared limits hold.
