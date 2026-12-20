# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261220T201638Z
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
| n_agents=10 | core | avoid_events | 5 | 1024 | 1042 | 61.11 | 959 | 1104 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.7111 | 0.712 | 0.1079 | 0.5662 | 0.8591 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 60.9 | 60.28 | 2.004 | 58.01 | 62.22 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118 | 117.9 | 0.3902 | 117.3 | 118.3 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.068 | 1.066 | 0.04829 | 0.9893 | 1.119 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4238 | 4239 | 83.07 | 4111 | 4332 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.591 | 1.478 | 0.3034 | 1.145 | 1.797 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.46 | 61.82 | 0.9004 | 60.84 | 63.01 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121 | 121.2 | 0.434 | 120.7 | 121.9 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.421 | 2.44 | 0.08105 | 2.366 | 2.575 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.338e+04 | 1.339e+04 | 73.84 | 1.331e+04 | 1.348e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.87 | 2.858 | 0.5449 | 2.292 | 3.572 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.18 | 62.21 | 0.2623 | 61.92 | 62.62 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 122.6 | 122.8 | 0.416 | 122.4 | 123.5 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.877 | 4.853 | 0.07332 | 4.734 | 4.919 |

## Limits

- All declared limits hold.
