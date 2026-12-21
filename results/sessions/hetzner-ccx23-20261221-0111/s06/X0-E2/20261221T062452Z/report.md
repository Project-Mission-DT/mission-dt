# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T062452Z
- Code: 5275d94ede069c2502952453282cd4a0c4b56013 on main
- Machine: AMD EPYC-Milan Processor, 4 logical CPUs (1 usable), Linux-6.8.0-155-generic-x86_64-with-glibc2.39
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
| n_agents=10 | core | avoid_events | 5 | 1063 | 1021 | 76.26 | 891 | 1074 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.964 | 0.976 | 0.1005 | 0.8483 | 1.112 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 61.64 | 61.25 | 1.613 | 58.75 | 63.12 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.5 | 118.6 | 0.3999 | 118.1 | 119.1 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9348 | 0.9996 | 0.1055 | 0.9195 | 1.152 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 3945 | 4014 | 226.8 | 3818 | 4372 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.387 | 1.556 | 0.3053 | 1.27 | 1.892 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.33 | 61.33 | 1.712 | 59.11 | 63.9 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.7 | 122.8 | 1.899 | 121.1 | 125.1 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 1.985 | 1.917 | 0.1157 | 1.783 | 2.025 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.356e+04 | 1.358e+04 | 93.43 | 1.346e+04 | 1.371e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 7.471 | 7.601 | 0.4513 | 7.178 | 8.099 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.17 | 61.96 | 0.3926 | 61.39 | 62.32 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 126 | 126 | 0.1116 | 125.9 | 126.2 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 3.983 | 3.985 | 0.03549 | 3.944 | 4.034 |

## Limits

- All declared limits hold.
