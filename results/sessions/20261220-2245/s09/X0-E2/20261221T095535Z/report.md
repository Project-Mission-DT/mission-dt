# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T095535Z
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
| n_agents=10 | core | avoid_events | 5 | 1039 | 1051 | 33.78 | 1014 | 1090 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.6542 | 0.8154 | 0.2469 | 0.6191 | 1.125 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 58.2 | 58.64 | 1.735 | 57.18 | 61.65 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.1 | 118.6 | 1.292 | 117.8 | 120.9 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.03 | 1.015 | 0.03488 | 0.9586 | 1.044 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4045 | 4039 | 229.3 | 3720 | 4367 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.252 | 1.238 | 0.08565 | 1.144 | 1.323 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.63 | 61.22 | 1.784 | 58.15 | 62.49 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.4 | 121.3 | 0.4551 | 120.7 | 121.9 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.319 | 2.309 | 0.04012 | 2.24 | 2.346 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.364e+04 | 1.357e+04 | 175.8 | 1.332e+04 | 1.372e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.496 | 2.654 | 0.529 | 2.201 | 3.544 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.3 | 62.32 | 0.2455 | 61.94 | 62.57 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 123 | 123.1 | 0.1131 | 123 | 123.3 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.726 | 4.747 | 0.0338 | 4.721 | 4.796 |

## Limits

- All declared limits hold.
