# X0-E4: CPU and peak memory of the core process (E4 of Paper 1)

Question: Does the core keep the resource footprint of Paper 1?

- Run: 20261220T043053Z
- Code: 3f394d52ea595b92b0c412bcdc9330be84993147 on p0-experiment-base with uncommitted changes
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 30 s run of the core process).
- The agents of E4 run in a second process and are not seeded; the metrics measure the core process only.
- Pass: overruns = 0 in every trial.
- Regression check against a baseline run: medians may not worsen by more than 20%.

## Trials

Evaluation trials planned 20: included 20, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| n_agents=0 | core | cpu_pct (%) | 5 | 0.03329 | 0.03329 | 0.02354 | 0 | 0.06659 |
| n_agents=0 | core | peak_rss_mib (MiB) | 5 | 22.47 | 22.49 | 0.06017 | 22.44 | 22.57 |
| n_agents=0 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=0 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | cpu_pct (%) | 5 | 1.033 | 1.04 | 0.02789 | 1 | 1.067 |
| n_agents=10 | core | peak_rss_mib (MiB) | 5 | 23.28 | 23.29 | 0.03008 | 23.27 | 23.34 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | cpu_pct (%) | 5 | 4.767 | 4.8 | 0.04714 | 4.767 | 4.867 |
| n_agents=50 | core | peak_rss_mib (MiB) | 5 | 24.08 | 24.07 | 0.0215 | 24.04 | 24.09 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | cpu_pct (%) | 5 | 10.7 | 10.71 | 0.05577 | 10.67 | 10.8 |
| n_agents=100 | core | peak_rss_mib (MiB) | 5 | 25.07 | 25.1 | 0.1502 | 24.89 | 25.26 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
