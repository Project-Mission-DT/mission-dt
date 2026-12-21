# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T053929Z
- Code: 5275d94ede069c2502952453282cd4a0c4b56013 on main
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 30 s run with one seed).
- A trial counts only if the core ran it to the end; failed trials are reported, never repeated silently.
- Pass: in every trial, frame_p99_ms <= 125 and overruns = 0.
- Regression check against baseline sessions (ADR 0004): the session median of a directed metric may not exceed the 99% prediction bound of one new session, and never counts below its floor; a regression is a deviation found again in a second session of the same code.
- Run on the reference machine (decision D42), inside WSL2, pinned to one core with taskset -c 0.

## Trials

Evaluation trials planned 40: included 40, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| n_agents=1 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=1 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.0661 | 0.06606 | 0.0002622 | 0.0658 | 0.0664 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1969 | 0.2011 | 0.0466 | 0.1373 | 0.2478 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2242 | 0.2633 | 0.08413 | 0.1986 | 0.4054 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.2486 | 0.248 | 0.001414 | 0.2456 | 0.2491 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3633 | 0.3641 | 0.03015 | 0.3171 | 0.3943 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.303 | 0.2977 | 0.03056 | 0.2677 | 0.3402 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1662 | 0.1596 | 0.01521 | 0.1325 | 0.1679 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.0939 | 0.09383 | 0.0003448 | 0.0933 | 0.0942 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2623 | 0.2441 | 0.04784 | 0.1759 | 0.293 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3304 | 0.3358 | 0.02487 | 0.3092 | 0.3746 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.2558 | 0.2593 | 0.0106 | 0.2493 | 0.2717 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.4928 | 0.5046 | 0.03162 | 0.4835 | 0.5605 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4525 | 0.4521 | 0.03236 | 0.4187 | 0.4911 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.258 | 0.258 | 0.001459 | 0.2562 | 0.2602 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1522 | 0.1523 | 0.0007735 | 0.1515 | 0.1536 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.3748 | 0.3787 | 0.01991 | 0.361 | 0.4097 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.4664 | 0.4547 | 0.04635 | 0.3783 | 0.4997 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.2503 | 0.2503 | 0.001727 | 0.2476 | 0.2524 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5813 | 0.5508 | 0.06029 | 0.4578 | 0.6039 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6452 | 0.6163 | 0.05287 | 0.5538 | 0.6616 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5396 | 0.5291 | 0.01745 | 0.5098 | 0.5439 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2419 | 0.2429 | 0.008889 | 0.2352 | 0.2576 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5419 | 0.5366 | 0.03293 | 0.4848 | 0.5732 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.6994 | 0.7498 | 0.1215 | 0.6672 | 0.9645 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.2622 | 0.2635 | 0.01292 | 0.2511 | 0.2836 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5224 | 0.5412 | 0.04591 | 0.5026 | 0.6196 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9325 | 0.9415 | 0.04074 | 0.8941 | 1.005 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9568 | 0.959 | 0.02746 | 0.9205 | 0.9891 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5608 | 0.5604 | 0.01058 | 0.55 | 0.5769 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.271 | 1.183 | 0.1654 | 0.903 | 1.294 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.673 | 1.633 | 0.2966 | 1.273 | 1.992 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.2658 | 0.2831 | 0.03882 | 0.2493 | 0.3313 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.678 | 1.69 | 0.1443 | 1.513 | 1.906 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.157 | 2.144 | 0.05164 | 2.062 | 2.2 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.246 | 2.265 | 0.04398 | 2.215 | 2.318 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.503 | 1.495 | 0.0511 | 1.414 | 1.554 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.415 | 2.444 | 0.5694 | 1.883 | 3.321 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 3.249 | 3.287 | 0.6002 | 2.682 | 4.187 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.2621 | 0.3024 | 0.07275 | 0.2476 | 0.4193 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 4.03 | 3.874 | 0.3153 | 3.334 | 4.106 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.452 | 5.53 | 0.1391 | 5.402 | 5.735 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.676 | 4.674 | 0.0369 | 4.613 | 4.704 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.495 | 2.506 | 0.04861 | 2.447 | 2.576 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 8.39 | 7.628 | 1.87 | 4.303 | 8.754 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.35 | 13.31 | 1.253 | 11.4 | 14.81 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.5504 | 0.5479 | 0.183 | 0.3684 | 0.8308 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.041 | 6.039 | 0.2444 | 5.672 | 6.282 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.32 | 10.31 | 0.2394 | 9.945 | 10.58 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.15 | 7.163 | 0.0587 | 7.11 | 7.258 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.955 | 6.882 | 0.4525 | 6.318 | 7.537 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 13.86 | 14.16 | 0.802 | 13.31 | 15.37 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 17.82 | 18.35 | 1.696 | 16.69 | 21.18 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4954 | 0.5003 | 0.13 | 0.3198 | 0.6706 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 8.925 | 9.177 | 0.6775 | 8.553 | 10.17 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 10.63 | 10.56 | 0.3041 | 10.15 | 10.95 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.17 | 10.16 | 0.03616 | 10.11 | 10.2 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
