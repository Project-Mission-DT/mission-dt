# X0-E4: CPU and peak memory of the core process (E4 of Paper 1)

Question: Does the core keep the resource footprint of Paper 1?

- Run: 20261220T213507Z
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
| n_agents=0 | core | cpu_pct (%) | 5 | 0.0333 | 0.0333 | 0.02354 | 0 | 0.06659 |
| n_agents=0 | core | peak_rss_mib (MiB) | 5 | 22.39 | 22.39 | 0.045 | 22.33 | 22.43 |
| n_agents=0 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=0 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | cpu_pct (%) | 5 | 1.033 | 1.047 | 0.01826 | 1.033 | 1.067 |
| n_agents=10 | core | peak_rss_mib (MiB) | 5 | 23.16 | 23.16 | 0.02857 | 23.13 | 23.19 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | cpu_pct (%) | 5 | 4.867 | 4.827 | 0.1116 | 4.633 | 4.9 |
| n_agents=50 | core | peak_rss_mib (MiB) | 5 | 23.9 | 23.91 | 0.05187 | 23.84 | 23.98 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | cpu_pct (%) | 5 | 10.53 | 10.52 | 0.09001 | 10.4 | 10.63 |
| n_agents=100 | core | peak_rss_mib (MiB) | 5 | 24.91 | 24.92 | 0.0651 | 24.83 | 25.01 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
