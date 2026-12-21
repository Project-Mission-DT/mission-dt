# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261221T021119Z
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
| n_agents=10 | core | avoid_events | 5 | 1016 | 1016 | 28.83 | 972 | 1050 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.7634 | 0.7479 | 0.1866 | 0.5509 | 1.006 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 58.36 | 59.62 | 2.001 | 57.87 | 62 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118 | 118 | 0.1717 | 117.8 | 118.2 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.042 | 1.025 | 0.04369 | 0.9504 | 1.056 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 3998 | 3973 | 169.6 | 3707 | 4161 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 0.9848 | 1.062 | 0.1959 | 0.9388 | 1.41 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.69 | 61.38 | 0.6909 | 60.37 | 62.09 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121.3 | 121.1 | 0.5264 | 120.4 | 121.6 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.312 | 2.318 | 0.03333 | 2.285 | 2.362 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.371e+04 | 1.366e+04 | 179.4 | 1.346e+04 | 1.384e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.814 | 2.678 | 0.4265 | 1.934 | 3.014 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.13 | 61.89 | 0.377 | 61.42 | 62.18 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 122.9 | 123 | 0.1738 | 122.8 | 123.2 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.768 | 4.78 | 0.03136 | 4.752 | 4.825 |

## Limits

- All declared limits hold.
