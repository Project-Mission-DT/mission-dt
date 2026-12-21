# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T092901Z
- Code: 5275d94ede069c2502952453282cd4a0c4b56013 on main
- Machine: AMD EPYC-Milan Processor, 4 logical CPUs (1 usable), Linux-6.8.0-155-generic-x86_64-with-glibc2.39
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 30 s run with one seed); errors are averaged inside a trial, never pooled across trials.
- The loss draws come from the trial seed, so every method sees the same losses.
- Regression check against baseline sessions (ADR 0004): the session median of a directed metric may not exceed the 99% prediction bound of one new session, and never counts below its floor; a regression is a deviation found again in a second session of the same code.

## Trials

Evaluation trials planned 15: included 15, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6032 | 0.6035 | 0.001893 | 0.6008 | 0.6056 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.462 | 1.462 | 0.01347 | 1.443 | 1.48 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6475 | 0.6262 | 0.04672 | 0.5638 | 0.6726 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6153 | 0.6153 | 0.004798 | 0.6081 | 0.6215 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.477 | 1.482 | 0.01587 | 1.47 | 1.509 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.841 | 1.878 | 0.14 | 1.736 | 2.109 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.722 | 0.7663 | 0.1054 | 0.6731 | 0.9065 |
| loss=0.05 | core | stale_pct (%) | 5 | 5.046 | 4.897 | 0.5425 | 4.339 | 5.632 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.623 | 0.624 | 0.004198 | 0.6211 | 0.6313 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.495 | 1.496 | 0.01498 | 1.481 | 1.52 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.785 | 1.83 | 0.1159 | 1.72 | 2.014 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8648 | 0.9336 | 0.1686 | 0.7913 | 1.191 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.562 | 9.398 | 0.856 | 7.968 | 10.28 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
