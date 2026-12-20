# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261220T153357Z
- Code: 8325546ea645303c6210004401abf6fe35f95521 on p0-experiment-base
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 40 s run with one seed).
- Pass: in every trial, frame_p99_ms <= 125 and overruns = 0.
- Regression check against a baseline run: medians may not worsen by more than 20%.

## Trials

Evaluation trials planned 15: included 15, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| n_agents=10 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | avoid_events | 5 | 1050 | 1047 | 24.03 | 1012 | 1073 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 1.007 | 1.014 | 0.3833 | 0.628 | 1.572 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 61.54 | 60.42 | 2.509 | 57.23 | 63.18 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.3 | 118.3 | 0.1514 | 118.1 | 118.5 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.061 | 1.052 | 0.03905 | 0.9868 | 1.09 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4134 | 4170 | 145.2 | 4043 | 4421 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.408 | 1.386 | 0.06942 | 1.271 | 1.449 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.35 | 61.62 | 1.082 | 60.17 | 62.93 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 121 | 121.2 | 0.4453 | 120.8 | 121.8 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.382 | 2.398 | 0.03793 | 2.358 | 2.451 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.346e+04 | 1.349e+04 | 113.6 | 1.334e+04 | 1.366e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.525 | 2.629 | 0.4711 | 2.176 | 3.177 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.29 | 62.38 | 0.5939 | 61.76 | 63.18 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 122.9 | 123.2 | 0.5749 | 122.9 | 124.2 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.813 | 4.837 | 0.07361 | 4.746 | 4.923 |

## Limits

- All declared limits hold.
