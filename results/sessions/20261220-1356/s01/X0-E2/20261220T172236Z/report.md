# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261220T172236Z
- Code: 75388e03cc3806785c602b5d520881977bdc652d on p0-experiment-base
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 40 s run with one seed).
- Pass: in every trial, frame_p99_ms <= 125 and overruns = 0.
- Regression check against baseline sessions (ADR 0004): the session median of a directed metric may not exceed the 95% prediction bound of one new session, and never counts below its floor.

## Trials

Evaluation trials planned 15: included 15, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| n_agents=10 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | avoid_events | 5 | 1016 | 1020 | 61.04 | 957 | 1096 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.6207 | 0.6625 | 0.08003 | 0.6016 | 0.7925 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 58.29 | 59.37 | 2.061 | 57.3 | 62.01 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.1 | 118.1 | 0.1137 | 117.9 | 118.2 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.041 | 1.041 | 0.05134 | 0.9885 | 1.098 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4072 | 4095 | 168.6 | 3935 | 4342 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.371 | 1.363 | 0.2629 | 0.9782 | 1.687 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 59.9 | 59.85 | 0.3027 | 59.47 | 60.23 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.1 | 121.1 | 0.2774 | 120.6 | 121.4 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.39 | 2.397 | 0.05245 | 2.328 | 2.47 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.35e+04 | 1.35e+04 | 138.7 | 1.329e+04 | 1.363e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 3.438 | 3.293 | 0.2752 | 2.854 | 3.518 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.27 | 62.16 | 0.3664 | 61.7 | 62.52 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 123.1 | 123 | 0.2902 | 122.6 | 123.4 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.888 | 4.902 | 0.03571 | 4.858 | 4.939 |

## Limits

- All declared limits hold.
