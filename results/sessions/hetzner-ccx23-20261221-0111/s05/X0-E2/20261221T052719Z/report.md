# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T052719Z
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
| n_agents=10 | core | avoid_events | 5 | 1017 | 1022 | 43.07 | 965 | 1066 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 1.017 | 1.027 | 0.04721 | 0.9718 | 1.082 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 61.97 | 60.67 | 2.749 | 57.51 | 63.39 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.2 | 118.8 | 1.465 | 117.9 | 121.4 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.032 | 1.082 | 0.1097 | 0.9825 | 1.232 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 3963 | 3946 | 54.84 | 3887 | 4009 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.508 | 1.54 | 0.147 | 1.386 | 1.779 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 63.68 | 62.88 | 1.402 | 61 | 64.18 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.3 | 122.6 | 2.43 | 120 | 125.4 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 1.955 | 2.039 | 0.1328 | 1.925 | 2.209 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.353e+04 | 1.352e+04 | 71.17 | 1.341e+04 | 1.36e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 7.227 | 7.361 | 0.8388 | 6.437 | 8.677 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.65 | 62.66 | 0.2741 | 62.28 | 63.01 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 126.4 | 126.6 | 0.9939 | 125.4 | 128.1 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.15 | 4.112 | 0.08231 | 3.965 | 4.156 |

## Limits

- All declared limits hold.
