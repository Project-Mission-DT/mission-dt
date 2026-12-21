# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T023437Z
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
| n_agents=10 | core | avoid_events | 5 | 1032 | 1030 | 47.88 | 963 | 1087 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 1.007 | 1.017 | 0.03846 | 0.9692 | 1.058 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 58.25 | 59.73 | 2.163 | 58 | 62.27 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.4 | 119.2 | 2.001 | 117.9 | 122.7 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.043 | 1.024 | 0.04976 | 0.956 | 1.08 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 3999 | 4018 | 243.2 | 3696 | 4284 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.787 | 1.779 | 0.1573 | 1.541 | 1.977 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 62.77 | 62.69 | 1.427 | 60.65 | 64.45 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.5 | 122.4 | 1.695 | 121.2 | 125.2 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.056 | 2.037 | 0.08845 | 1.893 | 2.131 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.357e+04 | 1.356e+04 | 112.7 | 1.338e+04 | 1.367e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 8.498 | 9.267 | 1.832 | 7.367 | 11.57 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.82 | 62.62 | 0.5486 | 61.88 | 63.11 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 126.4 | 126.4 | 0.2444 | 126.1 | 126.8 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.194 | 4.191 | 0.08209 | 4.067 | 4.291 |

## Limits

- All declared limits hold.
