# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T075933Z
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
| n_agents=10 | core | avoid_events | 5 | 1031 | 1041 | 30.91 | 1016 | 1090 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.7621 | 0.7872 | 0.08621 | 0.6943 | 0.9046 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 58.33 | 58.81 | 1.603 | 57.27 | 61.46 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.3 | 118.3 | 0.2605 | 118 | 118.6 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.129 | 1.129 | 0.06852 | 1.058 | 1.218 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4125 | 4077 | 242.7 | 3809 | 4405 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.392 | 1.417 | 0.06814 | 1.344 | 1.497 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.48 | 61.16 | 1.057 | 59.34 | 62.08 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.3 | 121.3 | 0.4148 | 120.6 | 121.7 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.453 | 2.461 | 0.04285 | 2.423 | 2.533 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.359e+04 | 1.358e+04 | 201.5 | 1.336e+04 | 1.383e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 3.246 | 3.19 | 0.4071 | 2.571 | 3.671 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.29 | 62.4 | 0.6779 | 61.54 | 63.41 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 123 | 123 | 0.05809 | 123 | 123.1 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 5.067 | 5.058 | 0.04861 | 4.993 | 5.108 |

## Limits

- All declared limits hold.
