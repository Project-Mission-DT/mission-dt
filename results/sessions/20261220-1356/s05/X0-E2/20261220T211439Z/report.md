# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261220T211439Z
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
| n_agents=10 | core | avoid_events | 5 | 1063 | 1017 | 83.61 | 891 | 1087 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.6557 | 0.8127 | 0.4019 | 0.6037 | 1.53 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 60.78 | 60.14 | 2.166 | 57.68 | 62.95 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118 | 118 | 0.1319 | 117.8 | 118.1 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.024 | 1.035 | 0.04615 | 0.9895 | 1.097 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4225 | 4117 | 250.1 | 3822 | 4337 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.42 | 1.256 | 0.2385 | 0.9607 | 1.438 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 60.85 | 60.85 | 1.211 | 59.14 | 62.43 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121 | 121 | 0.276 | 120.7 | 121.4 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.317 | 2.35 | 0.06318 | 2.297 | 2.43 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.36e+04 | 1.362e+04 | 138.6 | 1.349e+04 | 1.385e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.8 | 2.852 | 0.4864 | 2.176 | 3.488 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.3 | 62.37 | 0.3616 | 62.04 | 62.97 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 123.3 | 123.2 | 0.3634 | 122.7 | 123.6 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.794 | 4.778 | 0.03246 | 4.74 | 4.812 |

## Limits

- All declared limits hold.
