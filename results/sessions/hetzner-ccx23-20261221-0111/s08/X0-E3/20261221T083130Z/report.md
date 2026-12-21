# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T083130Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6043 | 0.605 | 0.002645 | 0.602 | 0.6091 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.458 | 1.467 | 0.01623 | 1.451 | 1.486 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6546 | 0.6298 | 0.04997 | 0.5637 | 0.6773 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6136 | 0.6149 | 0.002244 | 0.6127 | 0.6175 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.485 | 1.482 | 0.01379 | 1.466 | 1.5 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.832 | 1.875 | 0.1427 | 1.73 | 2.109 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7112 | 0.7596 | 0.1016 | 0.6727 | 0.8976 |
| loss=0.05 | core | stale_pct (%) | 5 | 5.002 | 4.937 | 0.5554 | 4.379 | 5.755 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6225 | 0.6236 | 0.003983 | 0.6197 | 0.6304 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.497 | 1.497 | 0.02052 | 1.478 | 1.529 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.781 | 1.813 | 0.1348 | 1.648 | 2.011 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8635 | 0.9197 | 0.155 | 0.7787 | 1.145 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.562 | 9.362 | 0.8659 | 7.923 | 10.26 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
