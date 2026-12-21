# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T034324Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.0672 | 0.06692 | 0.0009462 | 0.06591 | 0.0681 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1928 | 0.1975 | 0.02897 | 0.1625 | 0.2426 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2451 | 0.2791 | 0.06964 | 0.2275 | 0.39 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.2498 | 0.2621 | 0.01954 | 0.2491 | 0.294 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3648 | 0.3708 | 0.03943 | 0.3219 | 0.4265 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.3114 | 0.3036 | 0.0239 | 0.2713 | 0.3321 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.167 | 0.1625 | 0.01315 | 0.1391 | 0.1703 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.09499 | 0.09504 | 0.0005898 | 0.0943 | 0.0958 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2539 | 0.2446 | 0.07861 | 0.1553 | 0.3603 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3053 | 0.3195 | 0.05838 | 0.2671 | 0.4195 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.2506 | 0.2507 | 0.0023 | 0.2475 | 0.2539 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.4928 | 0.5049 | 0.03558 | 0.4604 | 0.5438 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4179 | 0.4379 | 0.05036 | 0.3917 | 0.5229 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2578 | 0.2524 | 0.01533 | 0.2253 | 0.2626 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0.08368 | 0.1871 | 0 | 0.4184 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1511 | 0.1518 | 0.001409 | 0.1504 | 0.1536 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.3663 | 0.3593 | 0.02493 | 0.3163 | 0.3804 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.3934 | 0.4049 | 0.04004 | 0.3771 | 0.4749 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.2522 | 0.2583 | 0.01369 | 0.2501 | 0.2826 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6216 | 0.6115 | 0.06629 | 0.5021 | 0.6802 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6034 | 0.6151 | 0.03498 | 0.5782 | 0.6545 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.511 | 0.5166 | 0.02613 | 0.4788 | 0.5419 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2402 | 0.2415 | 0.00232 | 0.2394 | 0.2447 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5446 | 0.5518 | 0.0814 | 0.4726 | 0.6754 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.6905 | 0.7274 | 0.081 | 0.6737 | 0.8702 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.2529 | 0.2534 | 0.0022 | 0.2508 | 0.2561 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5846 | 0.5795 | 0.06996 | 0.4876 | 0.6797 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9458 | 0.9397 | 0.02452 | 0.9072 | 0.972 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9524 | 0.9401 | 0.0211 | 0.9162 | 0.9603 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5599 | 0.5624 | 0.003938 | 0.5589 | 0.567 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.015 | 1.027 | 0.1803 | 0.838 | 1.268 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.339 | 1.301 | 0.1258 | 1.087 | 1.412 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.292 | 0.3388 | 0.1239 | 0.2491 | 0.546 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.655 | 1.645 | 0.2056 | 1.325 | 1.869 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.121 | 2.138 | 0.06641 | 2.09 | 2.253 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.239 | 2.247 | 0.03065 | 2.206 | 2.282 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.533 | 1.53 | 0.01609 | 1.508 | 1.546 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.46 | 2.403 | 0.2029 | 2.091 | 2.625 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 2.755 | 3.506 | 1.936 | 2.336 | 6.952 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.2829 | 0.3335 | 0.1137 | 0.2545 | 0.5264 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.831 | 3.839 | 0.1775 | 3.605 | 4.1 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.51 | 5.471 | 0.1081 | 5.353 | 5.594 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.628 | 4.631 | 0.05125 | 4.583 | 4.715 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.491 | 2.498 | 0.03137 | 2.455 | 2.537 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 8.304 | 7.743 | 1.333 | 5.503 | 8.937 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.17 | 13.62 | 1.597 | 12.13 | 16.35 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.4137 | 0.5159 | 0.1987 | 0.3108 | 0.7347 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.058 | 5.942 | 0.2123 | 5.668 | 6.122 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.06 | 10.09 | 0.202 | 9.863 | 10.41 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.126 | 7.136 | 0.04171 | 7.086 | 7.195 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.895 | 6.771 | 0.3738 | 6.163 | 7.14 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 15.54 | 15.24 | 1.727 | 13.09 | 17.57 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 19.51 | 18.68 | 1.277 | 17.19 | 19.71 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4466 | 0.4603 | 0.07704 | 0.3685 | 0.5625 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 8.849 | 8.735 | 0.7582 | 7.569 | 9.69 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 10.73 | 10.83 | 0.3646 | 10.38 | 11.27 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.19 | 10.23 | 0.1117 | 10.14 | 10.42 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
