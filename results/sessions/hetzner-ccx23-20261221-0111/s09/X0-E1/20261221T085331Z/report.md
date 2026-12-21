# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T085331Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.2302 | 0.2262 | 0.0163 | 0.2076 | 0.2483 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.302 | 0.3143 | 0.02624 | 0.2939 | 0.3548 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.3489 | 0.3495 | 0.03834 | 0.3025 | 0.3963 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 1.032 | 0.9926 | 0.7117 | 0.2662 | 2.073 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6936 | 0.691 | 0.02695 | 0.6504 | 0.715 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.577 | 0.5719 | 0.03849 | 0.5205 | 0.6225 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.3871 | 0.3809 | 0.02559 | 0.3509 | 0.4048 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.2375 | 0.2415 | 0.01689 | 0.2263 | 0.2675 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.3792 | 0.3775 | 0.07263 | 0.312 | 0.4886 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.7884 | 0.7513 | 0.341 | 0.3162 | 1.25 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 0.5687 | 0.8506 | 0.7416 | 0.1377 | 1.938 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.881 | 0.8384 | 0.1479 | 0.6628 | 1.021 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.7868 | 0.768 | 0.08836 | 0.6187 | 0.8457 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.4717 | 0.4783 | 0.03415 | 0.4351 | 0.5249 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.2895 | 0.293 | 0.009792 | 0.2812 | 0.3059 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.8784 | 0.8568 | 0.08886 | 0.7098 | 0.9515 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 1.007 | 1.84 | 1.273 | 0.9967 | 3.879 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 0.5961 | 0.5663 | 0.3571 | 0.2052 | 1.013 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.773 | 0.7646 | 0.1192 | 0.6113 | 0.9313 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 1.091 | 1.06 | 0.06951 | 0.9439 | 1.12 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.7271 | 0.7133 | 0.0258 | 0.6794 | 0.7352 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.4054 | 0.4052 | 0.008577 | 0.3975 | 0.4185 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 1.029 | 1.14 | 0.2144 | 0.9869 | 1.494 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 1.745 | 1.834 | 0.4786 | 1.473 | 2.648 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.7464 | 0.7415 | 0.03234 | 0.7011 | 0.7808 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7081 | 0.8224 | 0.2532 | 0.6826 | 1.273 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 1.435 | 1.424 | 0.07075 | 1.305 | 1.487 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.093 | 1.097 | 0.01909 | 1.079 | 1.129 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.7507 | 0.7626 | 0.02096 | 0.7474 | 0.7971 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.765 | 1.792 | 0.1706 | 1.547 | 1.982 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 2.687 | 3.079 | 1.312 | 1.981 | 5.294 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.6744 | 0.7999 | 0.3078 | 0.534 | 1.204 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 2.022 | 2.027 | 0.145 | 1.845 | 2.202 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.949 | 2.901 | 0.185 | 2.638 | 3.103 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.189 | 2.223 | 0.05577 | 2.184 | 2.311 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.933 | 1.94 | 0.03002 | 1.908 | 1.988 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 6.561 | 7.066 | 1.096 | 6.397 | 8.995 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 7.464 | 8.194 | 1.863 | 6.628 | 11.32 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 0.6284 | 0.8918 | 0.559 | 0.4082 | 1.822 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.157 | 3.372 | 0.6793 | 2.868 | 4.53 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 6.59 | 6.443 | 0.4261 | 5.811 | 6.802 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.249 | 4.29 | 0.08122 | 4.215 | 4.389 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 6.096 | 6.346 | 0.5312 | 5.891 | 7.202 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 12.21 | 12.05 | 0.4015 | 11.61 | 12.54 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 13.03 | 17.56 | 9.74 | 12.5 | 34.92 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 0.494 | 0.507 | 0.07043 | 0.43 | 0.5978 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.173 | 6.238 | 0.6059 | 5.509 | 7.041 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 8.217 | 8.113 | 1.022 | 6.841 | 9.187 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 6.571 | 6.587 | 0.06217 | 6.525 | 6.656 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0.05556 | 0.07618 | 0 | 0.1445 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 9.495 | 8.699 | 2.331 | 4.587 | 10.4 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 20.09 | 19.78 | 0.9633 | 18.11 | 20.53 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 25.93 | 25.85 | 2.226 | 22.9 | 28.1 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 0.7461 | 1.041 | 0.8606 | 0.3554 | 2.543 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 9.014 | 8.756 | 0.8208 | 7.456 | 9.638 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 14.59 | 14.88 | 1.006 | 13.72 | 16.46 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 9.037 | 8.964 | 0.2553 | 8.566 | 9.251 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0.0025 | 0.00559 | 0 | 0.0125 |

## Limits

- All declared limits hold.
