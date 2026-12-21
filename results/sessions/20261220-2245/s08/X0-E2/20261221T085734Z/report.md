# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T085734Z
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
| n_agents=10 | core | avoid_events | 5 | 1059 | 1033 | 73.1 | 952 | 1105 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.9234 | 0.8603 | 0.2063 | 0.5814 | 1.106 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 58.43 | 59.17 | 1.377 | 57.92 | 60.77 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118 | 118.5 | 1.382 | 117.6 | 120.9 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9943 | 1.011 | 0.05527 | 0.9619 | 1.084 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4090 | 4078 | 105.8 | 3971 | 4233 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.218 | 1.247 | 0.1826 | 1.011 | 1.517 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 60.51 | 60.88 | 1.188 | 59.91 | 62.72 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.1 | 121.1 | 0.2318 | 120.8 | 121.3 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.351 | 2.352 | 0.03213 | 2.32 | 2.395 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.348e+04 | 1.35e+04 | 60.96 | 1.345e+04 | 1.361e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.794 | 2.835 | 0.5518 | 2.053 | 3.523 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.28 | 61.97 | 0.5359 | 61.17 | 62.43 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 123.2 | 123 | 0.2243 | 122.7 | 123.2 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.766 | 4.771 | 0.05681 | 4.701 | 4.837 |

## Limits

- All declared limits hold.
