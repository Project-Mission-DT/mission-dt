# X0-E1: Frame compute time with N agents (E1 of Paper 1)

Question: Does the core keep the frame time of Paper 1?

- Run: 20261221T095102Z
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
| n_agents=1 | core | frame_p50_ms (ms) | 5 | 0.207 | 0.2048 | 0.01346 | 0.189 | 0.2237 |
| n_agents=1 | core | frame_p99_ms (ms) | 5 | 0.3579 | 0.3293 | 0.04581 | 0.2711 | 0.3679 |
| n_agents=1 | core | frame_max_ms (ms) | 5 | 0.4138 | 0.5144 | 0.2444 | 0.2809 | 0.8604 |
| n_agents=1 | core | release_jitter_p99_ms (ms) | 5 | 1.492 | 1.382 | 0.7516 | 0.2255 | 2.168 |
| n_agents=1 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7033 | 0.7591 | 0.1259 | 0.6504 | 0.9327 |
| n_agents=1 | core | actuation_lat_p99_ms (ms) | 5 | 0.6208 | 0.6434 | 0.08007 | 0.5448 | 0.7603 |
| n_agents=1 | core | core_cpu_pct (%) | 5 | 0.3729 | 0.3746 | 0.02647 | 0.343 | 0.4077 |
| n_agents=1 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=2 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=2 | core | frame_p50_ms (ms) | 5 | 0.2299 | 0.2305 | 0.02432 | 0.2048 | 0.265 |
| n_agents=2 | core | frame_p99_ms (ms) | 5 | 0.3445 | 0.38 | 0.1138 | 0.2764 | 0.5688 |
| n_agents=2 | core | frame_max_ms (ms) | 5 | 0.6786 | 1.766 | 2.548 | 0.4321 | 6.319 |
| n_agents=2 | core | release_jitter_p99_ms (ms) | 5 | 1.956 | 1.746 | 0.9589 | 0.2183 | 2.815 |
| n_agents=2 | core | telemetry_lat_p99_ms (ms) | 5 | 0.6447 | 0.6867 | 0.1211 | 0.6149 | 0.9022 |
| n_agents=2 | core | actuation_lat_p99_ms (ms) | 5 | 0.7007 | 0.6804 | 0.056 | 0.5858 | 0.7317 |
| n_agents=2 | core | core_cpu_pct (%) | 5 | 0.4708 | 0.4738 | 0.04804 | 0.4135 | 0.5464 |
| n_agents=2 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=5 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=5 | core | frame_p50_ms (ms) | 5 | 0.2903 | 0.2941 | 0.02388 | 0.2679 | 0.3291 |
| n_agents=5 | core | frame_p99_ms (ms) | 5 | 0.8053 | 0.7785 | 0.0787 | 0.6481 | 0.8535 |
| n_agents=5 | core | frame_max_ms (ms) | 5 | 0.9355 | 0.9766 | 0.1268 | 0.8329 | 1.164 |
| n_agents=5 | core | release_jitter_p99_ms (ms) | 5 | 1.121 | 1.086 | 0.7311 | 0.1618 | 1.876 |
| n_agents=5 | core | telemetry_lat_p99_ms (ms) | 5 | 0.8152 | 0.8201 | 0.1367 | 0.6456 | 1.021 |
| n_agents=5 | core | actuation_lat_p99_ms (ms) | 5 | 0.8733 | 0.9624 | 0.2055 | 0.7656 | 1.298 |
| n_agents=5 | core | core_cpu_pct (%) | 5 | 0.7131 | 0.7076 | 0.05784 | 0.6302 | 0.7891 |
| n_agents=5 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | frame_p50_ms (ms) | 5 | 0.399 | 0.3987 | 0.01237 | 0.3863 | 0.4127 |
| n_agents=10 | core | frame_p99_ms (ms) | 5 | 1.066 | 1.093 | 0.1407 | 0.9533 | 1.267 |
| n_agents=10 | core | frame_max_ms (ms) | 5 | 1.638 | 1.618 | 0.1202 | 1.459 | 1.787 |
| n_agents=10 | core | release_jitter_p99_ms (ms) | 5 | 0.1934 | 0.5434 | 0.6419 | 0.16 | 1.659 |
| n_agents=10 | core | telemetry_lat_p99_ms (ms) | 5 | 0.7055 | 0.6831 | 0.08146 | 0.5403 | 0.7384 |
| n_agents=10 | core | actuation_lat_p99_ms (ms) | 5 | 1.251 | 1.256 | 0.05505 | 1.201 | 1.345 |
| n_agents=10 | core | core_cpu_pct (%) | 5 | 1.041 | 1.056 | 0.04069 | 1.031 | 1.128 |
| n_agents=10 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=25 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=25 | core | frame_p50_ms (ms) | 5 | 0.7322 | 0.7393 | 0.02027 | 0.7179 | 0.7648 |
| n_agents=25 | core | frame_p99_ms (ms) | 5 | 1.855 | 1.846 | 0.4338 | 1.366 | 2.523 |
| n_agents=25 | core | frame_max_ms (ms) | 5 | 2.003 | 2.652 | 1.218 | 1.476 | 4.139 |
| n_agents=25 | core | release_jitter_p99_ms (ms) | 5 | 0.4494 | 0.5145 | 0.271 | 0.2261 | 0.9425 |
| n_agents=25 | core | telemetry_lat_p99_ms (ms) | 5 | 2.008 | 2.128 | 0.4231 | 1.628 | 2.723 |
| n_agents=25 | core | actuation_lat_p99_ms (ms) | 5 | 2.805 | 2.842 | 0.1899 | 2.675 | 3.165 |
| n_agents=25 | core | core_cpu_pct (%) | 5 | 2.21 | 2.227 | 0.09724 | 2.133 | 2.388 |
| n_agents=25 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | frame_p50_ms (ms) | 5 | 1.853 | 1.878 | 0.06811 | 1.808 | 1.986 |
| n_agents=50 | core | frame_p99_ms (ms) | 5 | 7.361 | 7.981 | 1.731 | 6.341 | 10.81 |
| n_agents=50 | core | frame_max_ms (ms) | 5 | 9.133 | 9.495 | 1.327 | 7.939 | 10.9 |
| n_agents=50 | core | release_jitter_p99_ms (ms) | 5 | 1.11 | 1.008 | 0.7476 | 0.2564 | 1.997 |
| n_agents=50 | core | telemetry_lat_p99_ms (ms) | 5 | 3.32 | 3.382 | 0.4002 | 2.956 | 3.92 |
| n_agents=50 | core | actuation_lat_p99_ms (ms) | 5 | 6.593 | 6.488 | 0.5032 | 5.729 | 6.971 |
| n_agents=50 | core | core_cpu_pct (%) | 5 | 4.344 | 4.307 | 0.1607 | 4.049 | 4.491 |
| n_agents=50 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=75 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=75 | core | frame_p50_ms (ms) | 5 | 6.019 | 6.018 | 0.08764 | 5.917 | 6.123 |
| n_agents=75 | core | frame_p99_ms (ms) | 5 | 11.76 | 11.74 | 1.204 | 10.4 | 13.6 |
| n_agents=75 | core | frame_max_ms (ms) | 5 | 15.15 | 17.76 | 7.328 | 11.55 | 28.88 |
| n_agents=75 | core | release_jitter_p99_ms (ms) | 5 | 1.229 | 1.59 | 1.07 | 0.3727 | 2.853 |
| n_agents=75 | core | telemetry_lat_p99_ms (ms) | 5 | 6.003 | 5.945 | 0.6274 | 5.056 | 6.77 |
| n_agents=75 | core | actuation_lat_p99_ms (ms) | 5 | 9.133 | 8.886 | 1.028 | 7.632 | 9.959 |
| n_agents=75 | core | core_cpu_pct (%) | 5 | 6.583 | 6.657 | 0.3301 | 6.361 | 7.201 |
| n_agents=75 | core | stale_pct (%) | 5 | 0 | 0.07556 | 0.1038 | 0 | 0.2 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | frame_p50_ms (ms) | 5 | 8.474 | 8.254 | 2.403 | 4.582 | 10.41 |
| n_agents=100 | core | frame_p99_ms (ms) | 5 | 22.68 | 22.97 | 3.711 | 18.88 | 27.4 |
| n_agents=100 | core | frame_max_ms (ms) | 5 | 30.95 | 29.92 | 5.289 | 21.09 | 35.1 |
| n_agents=100 | core | release_jitter_p99_ms (ms) | 5 | 1.306 | 1.218 | 0.8249 | 0.2143 | 2.055 |
| n_agents=100 | core | telemetry_lat_p99_ms (ms) | 5 | 11.05 | 9.697 | 2.028 | 6.948 | 11.3 |
| n_agents=100 | core | actuation_lat_p99_ms (ms) | 5 | 14.66 | 14.54 | 0.3954 | 13.96 | 14.99 |
| n_agents=100 | core | core_cpu_pct (%) | 5 | 9.32 | 9.148 | 0.4501 | 8.476 | 9.636 |
| n_agents=100 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
