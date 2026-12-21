# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T014835Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6012 | 0.602 | 0.002548 | 0.5998 | 0.6064 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.455 | 1.458 | 0.01493 | 1.441 | 1.477 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.646 | 0.6269 | 0.04675 | 0.565 | 0.6713 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6145 | 0.6158 | 0.004694 | 0.6108 | 0.6234 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.48 | 1.484 | 0.02119 | 1.466 | 1.521 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.831 | 1.873 | 0.1425 | 1.727 | 2.108 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7108 | 0.7587 | 0.1014 | 0.6725 | 0.8975 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.962 | 4.889 | 0.528 | 4.339 | 5.627 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6213 | 0.6227 | 0.004034 | 0.6189 | 0.6289 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.484 | 1.491 | 0.01668 | 1.478 | 1.519 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.784 | 1.814 | 0.1359 | 1.646 | 2.013 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8622 | 0.9186 | 0.1556 | 0.7767 | 1.144 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.599 | 9.395 | 0.8688 | 7.923 | 10.23 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
