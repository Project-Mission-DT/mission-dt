# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T030923Z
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
| n_agents=10 | core | avoid_events | 5 | 984 | 1002 | 64.22 | 936 | 1106 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.9981 | 0.9763 | 0.363 | 0.5458 | 1.451 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 58.33 | 59.33 | 1.883 | 57.53 | 61.74 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 117.9 | 117.9 | 0.3058 | 117.4 | 118.3 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.026 | 1.025 | 0.01098 | 1.01 | 1.038 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4055 | 4057 | 151.6 | 3898 | 4246 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.005 | 1.103 | 0.1668 | 0.9706 | 1.306 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 60.55 | 60.82 | 0.873 | 59.81 | 61.83 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.3 | 121.3 | 0.272 | 120.9 | 121.6 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.288 | 2.295 | 0.0434 | 2.24 | 2.361 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.351e+04 | 1.353e+04 | 142.9 | 1.335e+04 | 1.374e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.796 | 2.715 | 0.2261 | 2.369 | 2.939 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 61.83 | 62.01 | 0.4335 | 61.61 | 62.64 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 122.9 | 122.9 | 0.1893 | 122.6 | 123.2 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.723 | 4.725 | 0.0392 | 4.668 | 4.762 |

## Limits

- All declared limits hold.
