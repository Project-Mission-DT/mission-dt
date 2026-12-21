# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T101504Z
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
| n_agents=10 | core | avoid_events | 5 | 1060 | 1040 | 100.6 | 872 | 1134 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 1.258 | 1.336 | 0.2292 | 1.128 | 1.709 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 61.06 | 60.53 | 1.873 | 58.56 | 62.61 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 119.1 | 120 | 2.21 | 118.6 | 123.9 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.273 | 1.272 | 0.04959 | 1.198 | 1.323 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 3892 | 3941 | 170.2 | 3710 | 4126 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 2.072 | 2.108 | 0.4374 | 1.647 | 2.765 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.56 | 62.33 | 1.345 | 61.17 | 64.07 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 122.6 | 123.4 | 1.864 | 121.7 | 125.5 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.292 | 2.307 | 0.1773 | 2.079 | 2.517 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.335e+04 | 1.342e+04 | 174.1 | 1.325e+04 | 1.368e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 9.167 | 9.548 | 1.141 | 8.191 | 10.98 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.71 | 62.9 | 0.539 | 62.47 | 63.76 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 125.9 | 126.3 | 0.9908 | 125.6 | 128 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.643 | 4.639 | 0.159 | 4.468 | 4.817 |

## Limits

- All declared limits hold.
