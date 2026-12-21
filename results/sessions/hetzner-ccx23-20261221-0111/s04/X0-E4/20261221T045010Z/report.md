# X0-E4: CPU and peak memory of the core process (E4 of Paper 1)

Question: Does the core keep the resource footprint of Paper 1?

- Run: 20261221T045010Z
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
| n_agents=0 | core | cpu_pct (%) | 5 | 0.0333 | 0.05328 | 0.02978 | 0.0333 | 0.0999 |
| n_agents=0 | core | peak_rss_mib (MiB) | 5 | 22.29 | 22.29 | 0.04534 | 22.24 | 22.36 |
| n_agents=0 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=0 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=10 | core | cpu_pct (%) | 5 | 1.067 | 1.033 | 0.04713 | 0.9666 | 1.067 |
| n_agents=10 | core | peak_rss_mib (MiB) | 5 | 23.11 | 23.13 | 0.03843 | 23.09 | 23.19 |
| n_agents=10 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=10 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=50 | core | cpu_pct (%) | 5 | 4.033 | 4.04 | 0.05476 | 4 | 4.133 |
| n_agents=50 | core | peak_rss_mib (MiB) | 5 | 23.83 | 23.83 | 0.04276 | 23.77 | 23.88 |
| n_agents=50 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=50 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |
| n_agents=100 | core | cpu_pct (%) | 5 | 8.366 | 8.413 | 0.2155 | 8.199 | 8.766 |
| n_agents=100 | core | peak_rss_mib (MiB) | 5 | 24.82 | 24.8 | 0.05616 | 24.71 | 24.86 |
| n_agents=100 | core | frames | 5 | 240 | 240 | 0 | 240 | 240 |
| n_agents=100 | core | overruns | 5 | 0 | 0 | 0 | 0 | 0 |

## Limits

- All declared limits hold.
