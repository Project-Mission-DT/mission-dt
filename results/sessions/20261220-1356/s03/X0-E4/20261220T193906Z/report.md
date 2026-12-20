# X0-E4: CPU and peak memory of the core process (E4 of Paper 1)

Question: Does the core keep the resource footprint of Paper 1?

- Run: 20261220T193906Z
- Code: 75388e03cc3806785c602b5d520881977bdc652d on p0-experiment-base
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 30 s run of the core process).
- The agents of E4 run in a second process and are not seeded; the metrics measure the core process only.
- Pass: overruns = 0 in every trial.
- Regression check against baseline sessions (ADR 0004): the session median of a directed metric may not exceed the 95% prediction bound of one new session, and never counts below its floor.

## Trials

Evaluation trials planned 20: included 20, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| n_agents=0 | core | cpu_pct (%) | 5 | 0.03329 | 0.01998 | 0.01824 | 0 | 0.0333 |
| n_agents=0 | core | peak_rss_mib (MiB) | 5 | 22.35 | 22.36 | 0.02748 | 22.34 | 22.41 |
| n_agents=0 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=0 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | cpu_pct (%) | 5 | 1 | 0.9933 | 0.02789 | 0.9666 | 1.033 |
| n_agents=10 | core | peak_rss_mib (MiB) | 5 | 23.19 | 23.19 | 0.03132 | 23.14 | 23.23 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | cpu_pct (%) | 5 | 4.7 | 4.693 | 0.05964 | 4.633 | 4.767 |
| n_agents=50 | core | peak_rss_mib (MiB) | 5 | 23.95 | 23.93 | 0.04101 | 23.87 | 23.96 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | cpu_pct (%) | 5 | 10.37 | 10.37 | 0.17 | 10.1 | 10.57 |
| n_agents=100 | core | peak_rss_mib (MiB) | 5 | 25 | 25.01 | 0.1003 | 24.91 | 25.15 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
