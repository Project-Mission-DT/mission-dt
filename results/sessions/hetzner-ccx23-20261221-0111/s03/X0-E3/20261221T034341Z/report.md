# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T034341Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6013 | 0.6016 | 0.001857 | 0.5992 | 0.6038 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.455 | 1.458 | 0.01363 | 1.442 | 1.475 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6459 | 0.6236 | 0.04633 | 0.5616 | 0.6626 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.612 | 0.6124 | 0.002639 | 0.6092 | 0.6165 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.485 | 1.477 | 0.01153 | 1.461 | 1.486 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.833 | 1.873 | 0.1404 | 1.731 | 2.104 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7095 | 0.7594 | 0.1035 | 0.67 | 0.8984 |
| loss=0.05 | core | stale_pct (%) | 5 | 5.004 | 4.904 | 0.522 | 4.335 | 5.63 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6225 | 0.6241 | 0.004084 | 0.6191 | 0.6292 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.493 | 1.494 | 0.01957 | 1.476 | 1.525 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.86 | 2.18 | 0.8062 | 1.647 | 3.603 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8621 | 0.9248 | 0.1683 | 0.7755 | 1.178 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.562 | 9.383 | 0.8714 | 7.923 | 10.27 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
