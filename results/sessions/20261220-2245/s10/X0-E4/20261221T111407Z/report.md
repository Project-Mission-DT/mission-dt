# X0-E4: CPU and peak memory of the core process (E4 of Paper 1)

Question: Does the core keep the resource footprint of Paper 1?

- Run: 20261221T111407Z
- Code: 5275d94ede069c2502952453282cd4a0c4b56013 on main
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 30 s run of the core process).
- The agents of E4 run in a second process and are not seeded; the metrics measure the core process only.
- Pass: overruns = 0 in every trial.
- Regression check against baseline sessions (ADR 0004): the session median of a directed metric may not exceed the 99% prediction bound of one new session, and never counts below its floor; a regression is a deviation found again in a second session of the same code.

## Trials

Evaluation trials planned 20: included 20, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| n_agents=0 | core | cpu_pct (%) | 5 | 0 | 0.01332 | 0.01824 | 0 | 0.03329 |
| n_agents=0 | core | peak_rss_mib (MiB) | 5 | 22.34 | 22.34 | 0.006419 | 22.33 | 22.35 |
| n_agents=0 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=0 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | cpu_pct (%) | 5 | 1 | 0.9866 | 0.02981 | 0.9333 | 1 |
| n_agents=10 | core | peak_rss_mib (MiB) | 5 | 23.25 | 23.25 | 0.05973 | 23.18 | 23.31 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | cpu_pct (%) | 5 | 4.667 | 4.707 | 0.08945 | 4.633 | 4.833 |
| n_agents=50 | core | peak_rss_mib (MiB) | 5 | 23.95 | 23.94 | 0.02114 | 23.91 | 23.96 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | cpu_pct (%) | 5 | 10.33 | 10.37 | 0.1038 | 10.27 | 10.5 |
| n_agents=100 | core | peak_rss_mib (MiB) | 5 | 24.91 | 24.96 | 0.1188 | 24.84 | 25.14 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
