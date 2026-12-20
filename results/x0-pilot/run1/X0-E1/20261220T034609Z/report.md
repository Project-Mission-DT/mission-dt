# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261220T034609Z
- Code: 3f394d52ea595b92b0c412bcdc9330be84993147 on p0-experiment-base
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.07895 | 0.08992 | 0.02247 | 0.06967 | 0.1155 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.2258 | 0.243 | 0.07131 | 0.15 | 0.3273 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.3161 | 0.3347 | 0.1224 | 0.2085 | 0.517 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.2886 | 0.3087 | 0.1195 | 0.2215 | 0.5145 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3893 | 0.4216 | 0.09651 | 0.3538 | 0.5863 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.3312 | 0.3629 | 0.05098 | 0.3219 | 0.4344 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.1755 | 0.1902 | 0.03308 | 0.156 | 0.2412 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.1077 | 0.1163 | 0.02599 | 0.09922 | 0.1615 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.4768 | 0.4597 | 0.1071 | 0.3538 | 0.6118 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.5407 | 0.5064 | 0.1184 | 0.3687 | 0.6641 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.3247 | 0.3861 | 0.1704 | 0.2171 | 0.6533 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.4086 | 0.402 | 0.04549 | 0.3312 | 0.458 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4671 | 0.4653 | 0.04297 | 0.4053 | 0.5248 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.3078 | 0.3117 | 0.03967 | 0.2661 | 0.375 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1579 | 0.1684 | 0.02521 | 0.1548 | 0.2134 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.5703 | 0.5392 | 0.09762 | 0.4093 | 0.6427 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.7131 | 0.6848 | 0.1546 | 0.4229 | 0.8181 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.2518 | 0.2989 | 0.1144 | 0.2164 | 0.4925 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.5505 | 0.5318 | 0.05557 | 0.4485 | 0.5882 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6285 | 0.6655 | 0.07147 | 0.6125 | 0.7842 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5533 | 0.565 | 0.03159 | 0.5453 | 0.621 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.2775 | 0.2794 | 0.0387 | 0.2471 | 0.3432 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.6712 | 0.6217 | 0.09798 | 0.503 | 0.711 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.8053 | 0.8202 | 0.07048 | 0.7214 | 0.905 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.2631 | 0.2925 | 0.1004 | 0.2144 | 0.4681 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.509 | 0.5324 | 0.1106 | 0.4201 | 0.6962 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 1.041 | 1.071 | 0.1081 | 0.9828 | 1.25 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9961 | 1.022 | 0.06791 | 0.9721 | 1.141 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.5894 | 0.5994 | 0.02952 | 0.5712 | 0.6427 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.554 | 1.461 | 0.2738 | 0.979 | 1.632 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.656 | 1.57 | 0.2563 | 1.125 | 1.741 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.2969 | 0.3365 | 0.09174 | 0.2583 | 0.4576 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.472 | 1.49 | 0.32 | 1.17 | 1.918 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.411 | 2.411 | 0.08539 | 2.319 | 2.529 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.362 | 2.387 | 0.09921 | 2.294 | 2.553 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.62 | 1.614 | 0.05298 | 1.532 | 1.679 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 3.093 | 3.283 | 0.4755 | 2.864 | 4.068 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 3.278 | 3.654 | 0.895 | 3.02 | 5.218 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3046 | 0.3066 | 0.01083 | 0.2938 | 0.3233 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.454 | 3.426 | 0.25 | 3.072 | 3.749 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.63 | 5.653 | 0.1654 | 5.402 | 5.831 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.799 | 4.819 | 0.08415 | 4.737 | 4.931 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.61 | 2.638 | 0.08371 | 2.584 | 2.786 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 14.21 | 14.12 | 2.143 | 10.65 | 15.94 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 17.13 | 16.67 | 1.002 | 15.02 | 17.57 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.3746 | 0.3572 | 0.04381 | 0.2946 | 0.4014 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 7.421 | 7.644 | 1.018 | 6.564 | 9.304 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 9.839 | 9.628 | 0.8717 | 8.562 | 10.57 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.333 | 7.514 | 0.3429 | 7.189 | 8.033 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.848 | 6.364 | 1.066 | 4.558 | 7.233 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 13.95 | 14.5 | 2.232 | 11.91 | 17.93 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 19.45 | 19.59 | 0.6355 | 18.93 | 20.63 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.3965 | 0.4646 | 0.225 | 0.2898 | 0.8409 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 10.86 | 9.453 | 2.098 | 6.983 | 11.08 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 11.67 | 12.05 | 0.6395 | 11.46 | 12.91 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.59 | 10.56 | 0.1734 | 10.26 | 10.71 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
