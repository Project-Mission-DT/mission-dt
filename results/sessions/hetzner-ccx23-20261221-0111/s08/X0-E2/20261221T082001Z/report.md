# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T082001Z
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
| n_agents=10 | core | avoid_events | 5 | 1051 | 1071 | 35.98 | 1049 | 1133 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 1.214 | 1.185 | 0.08322 | 1.063 | 1.269 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 62.11 | 62.17 | 0.3392 | 61.75 | 62.67 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.9 | 119.7 | 1.741 | 118.7 | 122.8 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.262 | 1.23 | 0.06956 | 1.134 | 1.304 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4065 | 4012 | 147.1 | 3752 | 4112 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.827 | 1.717 | 0.1913 | 1.498 | 1.905 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 62.3 | 62.62 | 1.61 | 60.72 | 65.16 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.9 | 122.4 | 1.364 | 121.6 | 124.9 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.285 | 2.26 | 0.1076 | 2.147 | 2.374 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.35e+04 | 1.351e+04 | 86.12 | 1.342e+04 | 1.363e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 7.966 | 8.004 | 0.6692 | 7.171 | 8.836 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 63.02 | 63.04 | 0.316 | 62.6 | 63.41 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 126.4 | 126.4 | 0.438 | 125.8 | 127.1 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.417 | 4.402 | 0.1404 | 4.179 | 4.523 |

## Limits

- All declared limits hold.
