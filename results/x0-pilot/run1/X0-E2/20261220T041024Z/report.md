# X0-E2: Separation reaction latency with N agents (E2 of Paper 1)

Question: Does the separation rule keep its reaction latency and the 125 ms frame?

- Run: 20261220T041024Z
- Code: 3f394d52ea595b92b0c412bcdc9330be84993147 on p0-experiment-base with uncommitted changes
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
| n_agents=10 | core | avoid_events | 5 | 1032 | 1040 | 33.83 | 1007 | 1092 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.7631 | 0.784 | 0.1377 | 0.6077 | 0.9841 |
| n_agents=10 | core | swarm_lat_p50_ms (ms) | 5 | 58.2 | 58.97 | 1.444 | 58 | 61.44 |
| n_agents=10 | core | swarm_lat_p99_ms (ms) | 5 | 118.3 | 118.3 | 0.2252 | 118 | 118.6 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.018 | 1.042 | 0.04663 | 1.016 | 1.124 |
| n_agents=25 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | avoid_events | 5 | 4085 | 4002 | 178.4 | 3783 | 4182 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.405 | 1.403 | 0.2766 | 1.004 | 1.782 |
| n_agents=25 | core | swarm_lat_p50_ms (ms) | 5 | 61.82 | 61.76 | 1.243 | 60.47 | 63.44 |
| n_agents=25 | core | swarm_lat_p99_ms (ms) | 5 | 120.9 | 121 | 0.1379 | 120.9 | 121.2 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.45 | 2.423 | 0.0628 | 2.333 | 2.494 |
| n_agents=50 | core | frames | 5 | 320 | 320 | 0 | 320 | 320 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | avoid_events | 5 | 1.352e+04 | 1.357e+04 | 156.2 | 1.337e+04 | 1.374e+04 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 4.403 | 4.199 | 0.9221 | 2.98 | 5.087 |
| n_agents=50 | core | swarm_lat_p50_ms (ms) | 5 | 62.07 | 62.22 | 0.483 | 61.69 | 62.96 |
| n_agents=50 | core | swarm_lat_p99_ms (ms) | 5 | 122.1 | 122.2 | 0.334 | 121.9 | 122.7 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.929 | 4.965 | 0.08456 | 4.909 | 5.113 |

## Limits

- All declared limits hold.
