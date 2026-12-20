# X0-E4: CPU and peak memory of the core process (E4 of Paper 1)

Question: Does the core keep the resource footprint of Paper 1?

- Run: 20261220T155425Z
- Code: 8325546ea645303c6210004401abf6fe35f95521 on p0-experiment-base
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
| n_agents=0 | core | cpu_pct (%) | 5 | 0.0333 | 0.04661 | 0.01824 | 0.03329 | 0.06659 |
| n_agents=0 | core | peak_rss_mib (MiB) | 5 | 22.46 | 22.47 | 0.02492 | 22.45 | 22.51 |
| n_agents=0 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=0 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | cpu_pct (%) | 5 | 1.033 | 1.047 | 0.01826 | 1.033 | 1.067 |
| n_agents=10 | core | peak_rss_mib (MiB) | 5 | 23.29 | 23.36 | 0.1043 | 23.28 | 23.49 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | cpu_pct (%) | 5 | 4.833 | 4.88 | 0.08028 | 4.8 | 4.967 |
| n_agents=50 | core | peak_rss_mib (MiB) | 5 | 24.08 | 24.08 | 0.05631 | 24.03 | 24.17 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | cpu_pct (%) | 5 | 10.53 | 10.62 | 0.1788 | 10.5 | 10.93 |
| n_agents=100 | core | peak_rss_mib (MiB) | 5 | 25.04 | 25.02 | 0.03912 | 24.96 | 25.05 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
