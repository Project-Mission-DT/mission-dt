# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T060051Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.1935 | 0.2017 | 0.02985 | 0.1651 | 0.2336 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.2878 | 0.2882 | 0.03268 | 0.2521 | 0.3355 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.3858 | 0.8934 | 1.195 | 0.3128 | 3.03 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.3016 | 0.8694 | 0.8831 | 0.1564 | 1.84 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6182 | 0.6883 | 0.1225 | 0.5777 | 0.8628 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.6633 | 0.6254 | 0.1142 | 0.4804 | 0.7534 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.336 | 0.3669 | 0.07583 | 0.2785 | 0.4518 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.2277 | 0.2273 | 0.0312 | 0.1891 | 0.2714 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2999 | 0.5036 | 0.2929 | 0.2827 | 0.8347 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.743 | 1.888 | 2.541 | 0.6313 | 6.43 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.4765 | 0.6458 | 0.4065 | 0.1983 | 1.08 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6828 | 0.7268 | 0.1556 | 0.5836 | 0.9825 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.5946 | 0.723 | 0.2124 | 0.5581 | 1.046 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.4624 | 0.4903 | 0.08663 | 0.4037 | 0.6284 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.2845 | 0.2949 | 0.03284 | 0.2631 | 0.3333 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.803 | 0.8869 | 0.1189 | 0.7977 | 1.019 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 1.394 | 1.915 | 1.272 | 0.8108 | 3.467 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.1974 | 0.3864 | 0.4131 | 0.1347 | 1.113 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7098 | 0.7776 | 0.2005 | 0.5965 | 1.077 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 1.003 | 1.075 | 0.1221 | 0.989 | 1.269 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.6445 | 0.7216 | 0.1119 | 0.6371 | 0.8559 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.3792 | 0.39 | 0.04586 | 0.3457 | 0.4499 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 1.057 | 1.079 | 0.1401 | 0.9041 | 1.248 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 1.468 | 1.546 | 0.2465 | 1.364 | 1.979 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.1462 | 0.1831 | 0.06712 | 0.1318 | 0.2931 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6919 | 0.6695 | 0.1318 | 0.4559 | 0.7899 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 1.396 | 1.338 | 0.1956 | 1.104 | 1.557 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.9904 | 1.082 | 0.1499 | 0.967 | 1.303 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.6978 | 0.7451 | 0.08001 | 0.691 | 0.8787 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.547 | 1.565 | 0.2457 | 1.355 | 1.964 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 2.307 | 2.647 | 0.951 | 1.903 | 4.295 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.2115 | 0.2521 | 0.1837 | 0.09163 | 0.5579 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.911 | 2.184 | 0.457 | 1.817 | 2.785 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.928 | 3.011 | 0.4531 | 2.608 | 3.747 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.071 | 2.218 | 0.2521 | 2.011 | 2.582 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.795 | 1.862 | 0.1152 | 1.768 | 2.012 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 7.416 | 8.073 | 1.385 | 6.905 | 10.17 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 8.226 | 9.038 | 1.817 | 7.434 | 11.12 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3242 | 0.3412 | 0.07896 | 0.2342 | 0.4252 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 2.744 | 3.308 | 1.171 | 2.338 | 5.228 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.194 | 5.879 | 1.339 | 4.715 | 7.38 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.029 | 4.237 | 0.3554 | 3.946 | 4.765 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 6.286 | 6.005 | 0.6511 | 4.865 | 6.472 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 12.29 | 12.12 | 1.199 | 10.76 | 13.77 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 15.06 | 20.74 | 10.9 | 11.5 | 35.71 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.6566 | 0.6611 | 0.2906 | 0.2622 | 0.981 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.107 | 5.876 | 0.5643 | 5.192 | 6.553 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 9.349 | 9.695 | 1.606 | 8.391 | 12.38 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 6.147 | 6.427 | 0.6664 | 6.057 | 7.616 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 239.8 | 0.4472 | 239 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0.2 | 0.4472 | 0 | 1 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 4.644 | 5.834 | 2.562 | 4.442 | 10.38 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 19.65 | 20.34 | 3.866 | 17.14 | 26.95 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 23.87 | 77.53 | 118.4 | 22.36 | 289.3 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.3632 | 0.4366 | 0.2145 | 0.254 | 0.7922 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 6.674 | 7.684 | 2.125 | 6.489 | 11.45 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 14.68 | 14.49 | 0.857 | 13.39 | 15.52 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 8.457 | 8.84 | 0.8717 | 8.364 | 10.39 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0.07616 | 0.1703 | 0 | 0.3808 |

## Limits

- FAIL: trial 40 (seed 5, core, {"n_agents": 100}): overruns = 1, required <= 0
