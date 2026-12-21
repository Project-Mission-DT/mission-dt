# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T073532Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.06626 | 0.07534 | 0.02074 | 0.06573 | 0.1124 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1951 | 0.2126 | 0.04514 | 0.1817 | 0.2918 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2656 | 0.278 | 0.08126 | 0.1885 | 0.365 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.2545 | 0.2577 | 0.01449 | 0.2396 | 0.2765 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3648 | 0.3861 | 0.04557 | 0.3593 | 0.4661 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.3176 | 0.318 | 0.04547 | 0.2728 | 0.3817 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1655 | 0.1663 | 0.02328 | 0.1344 | 0.2002 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.09273 | 0.1008 | 0.01845 | 0.09224 | 0.1338 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2615 | 0.2513 | 0.07169 | 0.158 | 0.3485 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3134 | 0.3281 | 0.05524 | 0.2819 | 0.4238 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.2814 | 0.2757 | 0.03004 | 0.2409 | 0.3132 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.463 | 0.4589 | 0.05194 | 0.3722 | 0.5014 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.3846 | 0.4023 | 0.04454 | 0.3653 | 0.469 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2572 | 0.2691 | 0.02887 | 0.254 | 0.3207 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0.08368 | 0.1871 | 0 | 0.4184 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1502 | 0.1613 | 0.0262 | 0.1475 | 0.2081 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.3849 | 0.3978 | 0.0368 | 0.3735 | 0.4618 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.4379 | 0.496 | 0.127 | 0.3979 | 0.7073 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.2611 | 0.2621 | 0.01177 | 0.245 | 0.2752 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5598 | 0.5681 | 0.07178 | 0.4666 | 0.6616 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6249 | 0.6144 | 0.03759 | 0.5665 | 0.6554 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5069 | 0.5189 | 0.02799 | 0.505 | 0.5689 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.239 | 0.2471 | 0.01895 | 0.2359 | 0.2808 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5374 | 0.5596 | 0.06496 | 0.4999 | 0.6375 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.7854 | 0.7737 | 0.09804 | 0.6692 | 0.8687 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.27 | 0.2676 | 0.005881 | 0.2607 | 0.2745 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5453 | 0.5486 | 0.0647 | 0.4566 | 0.6125 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.9785 | 0.983 | 0.02804 | 0.952 | 1.029 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9534 | 0.9647 | 0.01791 | 0.9506 | 0.9856 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.579 | 0.5845 | 0.03465 | 0.5531 | 0.6426 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.189 | 1.206 | 0.127 | 1.017 | 1.336 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.419 | 1.4 | 0.1071 | 1.229 | 1.525 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.2999 | 0.2919 | 0.02566 | 0.2522 | 0.3142 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.252 | 1.331 | 0.1769 | 1.172 | 1.531 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.129 | 2.177 | 0.1138 | 2.058 | 2.303 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.286 | 2.327 | 0.06821 | 2.272 | 2.432 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.525 | 1.524 | 0.05999 | 1.463 | 1.605 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.792 | 2.762 | 0.4453 | 2.354 | 3.453 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 2.932 | 3.321 | 1.365 | 2.436 | 5.716 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3099 | 0.3067 | 0.03939 | 0.256 | 0.3628 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.716 | 3.716 | 0.2233 | 3.425 | 4.045 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.364 | 5.57 | 0.4531 | 5.221 | 6.345 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.695 | 4.72 | 0.1214 | 4.603 | 4.908 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.53 | 2.532 | 0.05384 | 2.477 | 2.61 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 8.546 | 9.057 | 3.751 | 4.515 | 13.31 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.34 | 13.94 | 1.295 | 12.85 | 15.99 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.389 | 0.3764 | 0.05792 | 0.2922 | 0.4396 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.13 | 6.088 | 0.1378 | 5.926 | 6.256 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.2 | 10.22 | 0.3197 | 9.928 | 10.73 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.169 | 7.256 | 0.241 | 7.104 | 7.683 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.631 | 6.691 | 0.4577 | 6.031 | 7.227 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 14.57 | 14.83 | 0.99 | 13.54 | 16.08 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 18.8 | 18.97 | 0.623 | 18.28 | 19.94 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4917 | 0.5049 | 0.1506 | 0.3039 | 0.6966 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 9.442 | 9.524 | 0.5522 | 8.907 | 10.31 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 10.86 | 11.61 | 1.567 | 10.15 | 13.63 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.15 | 10.24 | 0.2016 | 10.09 | 10.57 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
