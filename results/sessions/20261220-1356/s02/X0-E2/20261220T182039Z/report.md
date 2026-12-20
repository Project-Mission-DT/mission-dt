# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261220T182039Z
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
| n_agents=10 | core | avoid_events | 5 | 1017 | 1014 | 30.91 | 978 | 1056 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.8319 | 0.9111 | 0.3302 | 0.5886 | 1.458 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 58.33 | 59.25 | 1.953 | 57.44 | 61.43 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.1 | 118 | 0.3311 | 117.5 | 118.3 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.054 | 1.036 | 0.04206 | 0.9893 | 1.079 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4017 | 3950 | 171.3 | 3654 | 4085 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.232 | 1.153 | 0.1819 | 0.9568 | 1.348 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.37 | 60.89 | 0.8831 | 59.55 | 61.6 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 120.9 | 121.2 | 0.4662 | 120.8 | 121.8 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.384 | 2.368 | 0.04654 | 2.303 | 2.414 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.354e+04 | 1.354e+04 | 100.8 | 1.337e+04 | 1.362e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.89 | 2.944 | 0.2983 | 2.635 | 3.38 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 61.76 | 61.96 | 0.7428 | 61.18 | 62.96 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 123 | 123 | 0.1326 | 122.8 | 123.1 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.868 | 4.881 | 0.04008 | 4.834 | 4.934 |

## Limits

- All declared limits hold.
