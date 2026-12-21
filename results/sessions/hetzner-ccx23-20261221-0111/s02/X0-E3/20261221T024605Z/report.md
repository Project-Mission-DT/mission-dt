# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T024605Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6016 | 0.6019 | 0.001679 | 0.5996 | 0.6036 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.456 | 1.458 | 0.01465 | 1.441 | 1.479 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6452 | 0.6223 | 0.04437 | 0.5623 | 0.662 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6151 | 0.6149 | 0.005966 | 0.6076 | 0.624 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.482 | 1.483 | 0.01523 | 1.463 | 1.505 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.883 | 1.894 | 0.1404 | 1.733 | 2.106 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7117 | 0.761 | 0.1049 | 0.6687 | 0.8993 |
| loss=0.05 | core | stale_pct (%) | 5 | 5.004 | 4.93 | 0.5676 | 4.335 | 5.757 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6233 | 0.6241 | 0.003676 | 0.6206 | 0.6303 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.494 | 1.496 | 0.01511 | 1.476 | 1.519 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.779 | 1.828 | 0.1142 | 1.72 | 2.01 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8628 | 0.9194 | 0.1545 | 0.7755 | 1.143 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.478 | 9.363 | 0.8607 | 7.927 | 10.23 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
