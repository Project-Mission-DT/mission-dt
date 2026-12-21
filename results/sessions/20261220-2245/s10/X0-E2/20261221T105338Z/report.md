# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T105338Z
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
| n_agents=10 | core | avoid_events | 5 | 1026 | 1013 | 43.01 | 963 | 1062 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.6638 | 0.6682 | 0.1268 | 0.5374 | 0.8621 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 58.02 | 59.19 | 1.968 | 57.65 | 61.76 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 117.9 | 117.9 | 0.1143 | 117.7 | 118 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.042 | 1.023 | 0.04229 | 0.9763 | 1.071 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 3958 | 3982 | 198.6 | 3717 | 4204 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.096 | 1.078 | 0.06317 | 1 | 1.156 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.24 | 60.94 | 1.349 | 58.66 | 62.04 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.1 | 121.1 | 0.4295 | 120.5 | 121.6 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.302 | 2.314 | 0.06681 | 2.237 | 2.418 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.369e+04 | 1.363e+04 | 110.9 | 1.346e+04 | 1.373e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.701 | 2.713 | 0.3725 | 2.142 | 3.096 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.41 | 62.32 | 0.3734 | 61.69 | 62.6 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 123 | 123 | 0.1952 | 122.8 | 123.3 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.724 | 4.743 | 0.05756 | 4.679 | 4.822 |

## Limits

- All declared limits hold.
