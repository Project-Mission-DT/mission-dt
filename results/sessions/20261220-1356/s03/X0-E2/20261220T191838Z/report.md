# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261220T191838Z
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
| n_agents=10 | core | avoid_events | 5 | 1054 | 1057 | 25.42 | 1023 | 1094 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.7 | 0.6797 | 0.05554 | 0.5833 | 0.7242 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 58.72 | 59.43 | 1.957 | 57.5 | 61.68 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.3 | 118.4 | 0.3364 | 118 | 118.9 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.057 | 1.051 | 0.03527 | 0.99 | 1.08 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4160 | 4077 | 210.1 | 3852 | 4274 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.539 | 1.485 | 0.2103 | 1.156 | 1.724 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 60.59 | 61.26 | 1.145 | 60.45 | 63.09 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.5 | 121.4 | 0.4041 | 120.9 | 122 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.389 | 2.386 | 0.06128 | 2.33 | 2.48 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.354e+04 | 1.357e+04 | 73.21 | 1.35e+04 | 1.369e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.747 | 2.623 | 0.4057 | 2.135 | 3.028 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.32 | 62.34 | 0.4985 | 61.72 | 63.02 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 123.2 | 123.1 | 0.2834 | 122.6 | 123.3 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.844 | 4.86 | 0.06337 | 4.786 | 4.927 |

## Limits

- All declared limits hold.
