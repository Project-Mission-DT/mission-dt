# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T070131Z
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
| n_agents=10 | core | avoid_events | 5 | 1040 | 1020 | 95 | 891 | 1140 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.8035 | 0.9592 | 0.3889 | 0.562 | 1.489 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 61.09 | 61.07 | 2.012 | 57.94 | 63.22 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118 | 118.2 | 0.3852 | 117.8 | 118.8 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.078 | 1.095 | 0.08528 | 0.9822 | 1.216 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4103 | 4089 | 146.9 | 3914 | 4258 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.248 | 1.21 | 0.1365 | 1.013 | 1.35 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.89 | 61.68 | 1.415 | 59.37 | 63 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.1 | 121.1 | 0.1778 | 120.9 | 121.4 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.404 | 2.445 | 0.06322 | 2.391 | 2.527 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.352e+04 | 1.346e+04 | 89.54 | 1.336e+04 | 1.353e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.928 | 2.978 | 0.2522 | 2.675 | 3.372 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 61.88 | 61.86 | 0.5127 | 61.1 | 62.47 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 123.2 | 123.2 | 0.2455 | 122.9 | 123.4 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.833 | 5 | 0.2426 | 4.813 | 5.323 |

## Limits

- All declared limits hold.
