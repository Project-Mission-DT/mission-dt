# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261220T165835Z
- Code: 75388e03cc3806785c602b5d520881977bdc652d on p0-experiment-base
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 30 s run with one seed).
- A trial counts only if the core ran it to the end; failed trials are reported, never repeated silently.
- Pass: in every trial, frame_p99_ms <= 125 and overruns = 0.
- Regression check against baseline sessions (ADR 0004): the session median of a directed metric may not exceed the 95% prediction bound of one new session, and never counts below its floor.
- Run on the reference machine (decision D42), inside WSL2, pinned to one core with taskset -c 0.

## Trials

Evaluation trials planned 40: included 40, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| n_agents=1 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=1 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.07093 | 0.07177 | 0.00234 | 0.06959 | 0.07563 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.1944 | 0.2168 | 0.04255 | 0.1872 | 0.2897 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.3098 | 0.278 | 0.05202 | 0.2091 | 0.3225 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 0.3204 | 0.3203 | 0.02115 | 0.298 | 0.3516 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.3958 | 0.3984 | 0.06746 | 0.3314 | 0.4957 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.2921 | 0.3008 | 0.01396 | 0.2887 | 0.3183 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.172 | 0.1668 | 0.0159 | 0.1386 | 0.1775 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.09867 | 0.09886 | 0.002301 | 0.09624 | 0.1014 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.2722 | 0.278 | 0.04697 | 0.2211 | 0.3419 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.3389 | 0.3474 | 0.04389 | 0.2858 | 0.4049 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.3461 | 0.3378 | 0.02364 | 0.3043 | 0.3585 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.531 | 0.522 | 0.06947 | 0.432 | 0.6082 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.4237 | 0.4261 | 0.01398 | 0.4094 | 0.4473 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.2648 | 0.2651 | 0.003909 | 0.2618 | 0.2714 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0.08351 | 0.1867 | 0 | 0.4175 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.1533 | 0.1547 | 0.002866 | 0.1519 | 0.1583 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.3968 | 0.4041 | 0.02855 | 0.3761 | 0.443 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.5175 | 0.5151 | 0.06109 | 0.4333 | 0.5912 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.309 | 0.3108 | 0.01125 | 0.2998 | 0.3259 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6242 | 0.6223 | 0.03746 | 0.5705 | 0.6738 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.6557 | 0.6414 | 0.04915 | 0.5858 | 0.6888 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.5127 | 0.5193 | 0.03017 | 0.4765 | 0.5518 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.247 | 0.247 | 0.002529 | 0.2446 | 0.251 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 0.5795 | 0.6171 | 0.07394 | 0.5602 | 0.7348 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 0.7303 | 0.7567 | 0.06806 | 0.6978 | 0.8453 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.3246 | 0.317 | 0.02501 | 0.283 | 0.3489 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.622 | 0.6335 | 0.08852 | 0.5457 | 0.7689 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 0.988 | 1.019 | 0.05543 | 0.9828 | 1.113 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 0.96 | 0.9536 | 0.01748 | 0.9232 | 0.9671 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.567 | 0.569 | 0.007283 | 0.5595 | 0.5782 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.156 | 1.205 | 0.154 | 1.108 | 1.477 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 1.569 | 1.504 | 0.2073 | 1.153 | 1.674 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.3046 | 0.3346 | 0.09247 | 0.2663 | 0.4975 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 1.69 | 1.75 | 0.2443 | 1.456 | 2.09 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.187 | 2.193 | 0.07881 | 2.122 | 2.324 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.295 | 2.308 | 0.07009 | 2.224 | 2.415 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.506 | 1.504 | 0.03321 | 1.452 | 1.543 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 2.628 | 2.736 | 0.3752 | 2.251 | 3.252 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 2.938 | 3.225 | 0.8973 | 2.328 | 4.621 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.3319 | 0.3294 | 0.05164 | 0.278 | 0.4061 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.739 | 3.854 | 0.2914 | 3.574 | 4.337 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 5.526 | 5.593 | 0.174 | 5.393 | 5.849 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.71 | 4.725 | 0.07234 | 4.653 | 4.844 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 2.508 | 2.5 | 0.01399 | 2.48 | 2.512 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 8.783 | 9.532 | 2.26 | 7.91 | 13.48 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 14.06 | 13.68 | 1.653 | 11.14 | 15.21 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.4063 | 0.418 | 0.09517 | 0.3271 | 0.5436 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.133 | 6.251 | 0.3268 | 6.013 | 6.823 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 10.43 | 10.42 | 0.1782 | 10.17 | 10.67 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 7.255 | 7.233 | 0.07234 | 7.126 | 7.295 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 6.673 | 6.664 | 0.1045 | 6.495 | 6.766 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 13.98 | 13.9 | 1.584 | 11.86 | 16.15 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 17.9 | 18.37 | 1.869 | 16.19 | 21.26 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.4734 | 0.4828 | 0.03285 | 0.4459 | 0.528 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 9.168 | 9.433 | 0.7191 | 8.659 | 10.55 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 11.36 | 11.63 | 0.6709 | 11.04 | 12.68 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 10.25 | 10.23 | 0.06142 | 10.14 | 10.3 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
