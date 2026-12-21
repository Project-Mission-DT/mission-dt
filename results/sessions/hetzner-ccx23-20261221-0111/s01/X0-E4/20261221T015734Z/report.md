# X0-E4: CPU and peak memory of the core process (E4 of Paper 1)

Question: Does the core keep the resource footprint of Paper 1?

- Run: 20261221T015734Z
- Code: 5275d94ede069c2502952453282cd4a0c4b56013 on main
- Machine: AMD EPYC-Milan Processor, 4 logical CPUs (1 usable), Linux-6.8.0-155-generic-x86_64-with-glibc2.39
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
| n_agents=0 | core | cpu_pct (%) | 5 | 0.0333 | 0.05328 | 0.02978 | 0.03329 | 0.09989 |
| n_agents=0 | core | peak_rss_mib (MiB) | 5 | 22.28 | 22.3 | 0.04258 | 22.26 | 22.37 |
| n_agents=0 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=0 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | cpu_pct (%) | 5 | 1.067 | 1.073 | 0.04346 | 1.033 | 1.133 |
| n_agents=10 | core | peak_rss_mib (MiB) | 5 | 23.12 | 23.12 | 0.06155 | 23.04 | 23.2 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | cpu_pct (%) | 5 | 4.066 | 4.193 | 0.2662 | 4.033 | 4.664 |
| n_agents=50 | core | peak_rss_mib (MiB) | 5 | 23.91 | 23.9 | 0.07247 | 23.81 | 23.98 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | cpu_pct (%) | 5 | 8.366 | 8.353 | 0.1346 | 8.199 | 8.499 |
| n_agents=100 | core | peak_rss_mib (MiB) | 5 | 24.83 | 24.83 | 0.118 | 24.7 | 25.02 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
