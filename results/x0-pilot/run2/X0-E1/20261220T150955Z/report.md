# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261220T150955Z
- Code: 8325546ea645303c6210004401abf6fe35f95521 on p0-experiment-base
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 30 s run with one seed).
- A trial counts only if the core ran it to the end; failed trials are reported, never repeated silently.
- Pass: in every trial, frame_p99_ms <= 125 and overruns = 0.
- Regression check against a baseline run: medians may not worsen by more than 20%.
- Run on the reference machine (decision D42), inside WSL2, pinned to one core with taskset -c 0.

## Trials

Evaluation trials planned 40: included 40, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| n_agents=1 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=1 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.0763 | 0.08688 | 0.02353 | 0.0707 | 0.1279 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.2351 | 0.2348 | 0.02263 | 0.2061 | 0.2654 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.3283 | 0.3188 | 0.06364 | 0.2557 | 0.4148 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.2799 | 0.2772 | 0.01424 | 0.2538 | 0.2914 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.447 | 0.4404 | 0.08463 | 0.3598 | 0.5693 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.3538 | 0.3535 | 0.05547 | 0.2923 | 0.4263 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1784 | 0.1917 | 0.03232 | 0.1734 | 0.249 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.1012 | 0.101 | 0.002802 | 0.0965 | 0.1039 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2712 | 0.265 | 0.03084 | 0.215 | 0.2953 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3151 | 0.3145 | 0.03546 | 0.2613 | 0.361 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.2532 | 0.2612 | 0.01741 | 0.2517 | 0.2922 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5572 | 0.5602 | 0.0555 | 0.5095 | 0.6464 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4492 | 0.4461 | 0.01357 | 0.4282 | 0.464 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2709 | 0.2699 | 0.004571 | 0.2621 | 0.2739 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1625 | 0.1632 | 0.004797 | 0.1591 | 0.1708 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.4361 | 0.4516 | 0.07043 | 0.3613 | 0.5536 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.4932 | 0.5028 | 0.08582 | 0.3878 | 0.6275 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.2609 | 0.265 | 0.02259 | 0.2345 | 0.2967 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6275 | 0.6321 | 0.06526 | 0.5665 | 0.7336 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6723 | 0.6662 | 0.03275 | 0.618 | 0.7045 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5502 | 0.5432 | 0.01652 | 0.5249 | 0.5616 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2486 | 0.2519 | 0.01435 | 0.2408 | 0.2765 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5665 | 0.5639 | 0.02157 | 0.536 | 0.5848 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.7172 | 0.7476 | 0.08247 | 0.6882 | 0.8885 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.2509 | 0.2507 | 0.002591 | 0.2471 | 0.254 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6933 | 0.6876 | 0.04572 | 0.6216 | 0.7355 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 1.073 | 1.066 | 0.03157 | 1.025 | 1.108 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9622 | 0.9706 | 0.0345 | 0.9249 | 1.007 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5914 | 0.5838 | 0.01974 | 0.5579 | 0.602 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.269 | 1.161 | 0.1805 | 0.9009 | 1.311 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.456 | 1.438 | 0.2411 | 1.164 | 1.791 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.2583 | 0.2831 | 0.0515 | 0.2499 | 0.3723 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.502 | 1.593 | 0.1707 | 1.474 | 1.883 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.21 | 2.192 | 0.07356 | 2.086 | 2.263 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.342 | 2.338 | 0.03416 | 2.292 | 2.383 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.503 | 1.501 | 0.04823 | 1.452 | 1.564 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.441 | 2.302 | 0.3058 | 1.826 | 2.547 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 2.958 | 3.044 | 0.6949 | 2.346 | 4.177 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3154 | 0.3183 | 0.05314 | 0.255 | 0.382 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.722 | 3.743 | 0.1756 | 3.569 | 3.957 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.722 | 5.694 | 0.2463 | 5.338 | 5.94 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.682 | 4.712 | 0.07669 | 4.655 | 4.847 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.536 | 2.529 | 0.02012 | 2.5 | 2.552 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 9.429 | 9.091 | 1.65 | 6.559 | 11.06 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.89 | 13.99 | 0.7601 | 13.15 | 15.22 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.4516 | 0.4241 | 0.0817 | 0.2908 | 0.493 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.032 | 6.014 | 0.159 | 5.771 | 6.213 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.22 | 10.23 | 0.09791 | 10.11 | 10.35 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.262 | 7.267 | 0.06458 | 7.196 | 7.372 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 7.202 | 6.983 | 0.4171 | 6.324 | 7.298 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 16.32 | 15.78 | 2.173 | 12.99 | 18.48 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 20.21 | 19.95 | 1.407 | 18.36 | 21.96 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4742 | 0.5229 | 0.1589 | 0.3527 | 0.7757 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 9.992 | 9.826 | 1.225 | 7.874 | 11.08 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 11.67 | 11.99 | 1.049 | 10.98 | 13.24 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.3 | 10.32 | 0.05025 | 10.27 | 10.39 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
