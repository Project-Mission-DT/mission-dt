# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T065822Z
- Code: 5275d94ede069c2502952453282cd4a0c4b56013 on main
- Machine: AMD EPYC-Milan Processor, 4 logical CPUs (1 usable), Linux-6.8.0-155-generic-x86_64-with-glibc2.39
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.2041 | 0.1988 | 0.02116 | 0.165 | 0.2191 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.2952 | 0.3092 | 0.06029 | 0.2383 | 0.4019 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.4395 | 0.4085 | 0.0835 | 0.3064 | 0.4995 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.2865 | 0.6128 | 0.5549 | 0.1409 | 1.357 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7024 | 0.6887 | 0.1045 | 0.5555 | 0.8318 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.5817 | 0.6158 | 0.1548 | 0.4735 | 0.8605 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.3892 | 0.3603 | 0.0489 | 0.2821 | 0.3942 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.2325 | 0.2296 | 0.0253 | 0.1875 | 0.2535 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.3993 | 0.4155 | 0.09264 | 0.3442 | 0.5724 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.8873 | 1.013 | 0.5669 | 0.4236 | 1.691 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 1.053 | 1.193 | 0.7995 | 0.2545 | 2.37 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7212 | 0.7317 | 0.2456 | 0.5026 | 1.128 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.6697 | 0.7648 | 0.2126 | 0.596 | 1.128 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.4704 | 0.4758 | 0.07135 | 0.3724 | 0.5679 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.2845 | 0.2875 | 0.007966 | 0.2792 | 0.2978 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.8558 | 0.8548 | 0.02584 | 0.827 | 0.8925 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 1.125 | 1.631 | 1.291 | 0.8808 | 3.921 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.1909 | 0.5642 | 0.7367 | 0.1518 | 1.865 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.788 | 0.8194 | 0.1026 | 0.7248 | 0.9305 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 1.102 | 1.091 | 0.02742 | 1.044 | 1.112 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.6926 | 0.7083 | 0.03662 | 0.6797 | 0.7685 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.3904 | 0.3959 | 0.01748 | 0.3745 | 0.4183 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 1.079 | 1.125 | 0.1887 | 0.969 | 1.447 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 1.771 | 2.268 | 1.076 | 1.503 | 4.103 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.1902 | 0.1875 | 0.03579 | 0.1403 | 0.2386 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.8528 | 0.8215 | 0.1326 | 0.663 | 1.003 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 1.277 | 1.272 | 0.04694 | 1.206 | 1.331 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.041 | 1.041 | 0.02438 | 1.002 | 1.065 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.7551 | 0.7498 | 0.01343 | 0.726 | 0.7582 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.803 | 1.813 | 0.3086 | 1.371 | 2.24 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.96 | 2.014 | 0.2609 | 1.71 | 2.416 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.448 | 0.5885 | 0.4696 | 0.2239 | 1.391 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 2.379 | 2.303 | 0.1906 | 2.038 | 2.47 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.712 | 2.864 | 0.2554 | 2.639 | 3.213 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.173 | 2.179 | 0.04328 | 2.133 | 2.237 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.92 | 1.926 | 0.03637 | 1.892 | 1.985 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 6.996 | 7.235 | 0.9041 | 6.572 | 8.819 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 9.293 | 9.648 | 2.17 | 7.375 | 12.74 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3871 | 0.4649 | 0.3432 | 0.2075 | 1.043 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 2.741 | 2.841 | 0.3558 | 2.546 | 3.44 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.636 | 5.84 | 0.4627 | 5.521 | 6.629 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.182 | 4.177 | 0.06698 | 4.078 | 4.266 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0.003334 | 0.007455 | 0 | 0.01667 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 6.402 | 6.409 | 0.2611 | 6.042 | 6.755 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 11.72 | 12.32 | 1.209 | 11.12 | 14.06 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.23 | 19.89 | 9.427 | 12.96 | 32.46 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.6108 | 0.4878 | 0.1998 | 0.2636 | 0.6755 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.247 | 5.907 | 0.698 | 4.819 | 6.58 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 7.785 | 8.09 | 0.9222 | 7.202 | 9.377 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 6.376 | 6.401 | 0.1647 | 6.207 | 6.66 |
| n_agents=75 | core | stale_pct (%) | 5 | 0.005556 | 0.03667 | 0.05715 | 0 | 0.1333 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 7.613 | 6.619 | 1.451 | 4.922 | 7.787 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 19.65 | 19.98 | 1.425 | 18.06 | 21.9 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 24.45 | 26.28 | 3.018 | 23.57 | 30.27 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.8241 | 0.87 | 0.9192 | 0.08564 | 2.392 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 8.038 | 7.882 | 0.7248 | 6.645 | 8.563 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 15.33 | 15.58 | 0.7885 | 14.71 | 16.6 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 8.685 | 8.677 | 0.07731 | 8.568 | 8.756 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0.006668 | 0.01491 | 0 | 0.03334 |

## Limits

- All declared limits hold.
