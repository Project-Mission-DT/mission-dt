# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T063730Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.06788 | 0.06968 | 0.005316 | 0.0663 | 0.0791 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1905 | 0.2027 | 0.02213 | 0.1832 | 0.2274 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.2162 | 0.2321 | 0.04305 | 0.1911 | 0.298 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.253 | 0.2661 | 0.02474 | 0.2512 | 0.3093 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.4013 | 0.3896 | 0.05338 | 0.3276 | 0.4513 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.3207 | 0.3185 | 0.01797 | 0.2885 | 0.3343 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1664 | 0.1641 | 0.01688 | 0.1359 | 0.1811 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.0937 | 0.09456 | 0.001816 | 0.09311 | 0.09762 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2124 | 0.2272 | 0.05881 | 0.1613 | 0.299 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.2627 | 0.2793 | 0.02942 | 0.2583 | 0.3262 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.2532 | 0.2569 | 0.007563 | 0.2504 | 0.2682 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.4792 | 0.49 | 0.01705 | 0.4766 | 0.51 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.427 | 0.4194 | 0.02114 | 0.3836 | 0.4385 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2579 | 0.2534 | 0.0166 | 0.2247 | 0.268 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0.08368 | 0.1871 | 0 | 0.4184 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1512 | 0.1508 | 0.0007681 | 0.1499 | 0.1515 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.3781 | 0.3729 | 0.03734 | 0.318 | 0.4197 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.4004 | 0.4128 | 0.02928 | 0.3859 | 0.4499 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.255 | 0.2612 | 0.01307 | 0.2504 | 0.2792 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6278 | 0.6216 | 0.09003 | 0.5023 | 0.7198 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.607 | 0.5943 | 0.03781 | 0.5476 | 0.6399 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5055 | 0.513 | 0.01547 | 0.5042 | 0.5403 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2384 | 0.2424 | 0.008096 | 0.2379 | 0.2567 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5168 | 0.5116 | 0.02328 | 0.4738 | 0.5366 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.6914 | 0.6533 | 0.09635 | 0.4839 | 0.7203 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.2487 | 0.2473 | 0.006854 | 0.2354 | 0.2529 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5682 | 0.5686 | 0.02893 | 0.5307 | 0.6115 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.941 | 0.9468 | 0.02808 | 0.9198 | 0.9944 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9505 | 0.9391 | 0.02027 | 0.9163 | 0.958 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5661 | 0.5673 | 0.006266 | 0.5615 | 0.5778 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.132 | 1.16 | 0.05905 | 1.102 | 1.225 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.282 | 1.36 | 0.2557 | 1.152 | 1.784 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.2649 | 0.3074 | 0.07385 | 0.251 | 0.4279 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.761 | 1.716 | 0.1997 | 1.487 | 1.904 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.136 | 2.14 | 0.09791 | 1.984 | 2.228 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.311 | 2.301 | 0.0311 | 2.26 | 2.338 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.516 | 1.495 | 0.05091 | 1.436 | 1.553 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.404 | 2.354 | 0.1979 | 2.135 | 2.545 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 2.596 | 3.107 | 1.206 | 2.46 | 5.257 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.2709 | 0.3056 | 0.06621 | 0.2464 | 0.3983 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.791 | 3.834 | 0.2063 | 3.549 | 4.103 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.686 | 5.651 | 0.1502 | 5.426 | 5.824 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.661 | 4.655 | 0.03291 | 4.615 | 4.696 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.467 | 2.467 | 0.02658 | 2.441 | 2.505 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 7.801 | 7.132 | 1.948 | 4.058 | 9.06 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.25 | 13.65 | 0.743 | 13.04 | 14.79 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.4033 | 0.5148 | 0.2594 | 0.3514 | 0.9733 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 5.888 | 5.942 | 0.1169 | 5.829 | 6.081 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.29 | 10.29 | 0.1978 | 10.09 | 10.55 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.193 | 7.196 | 0.05637 | 7.124 | 7.276 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 7.024 | 6.952 | 0.4787 | 6.389 | 7.474 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 14.14 | 14.01 | 0.9933 | 12.82 | 15.19 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 19.92 | 19.91 | 0.3671 | 19.33 | 20.34 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4244 | 0.4065 | 0.04848 | 0.3294 | 0.4551 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 9.369 | 9.211 | 0.4756 | 8.598 | 9.692 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 10.74 | 10.8 | 0.4832 | 10.32 | 11.52 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.09 | 10.11 | 0.06114 | 10.06 | 10.2 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
