# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T041855Z
- Code: 5275d94ede069c2502952453282cd4a0c4b56013 on main
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6056 | 0.6046 | 0.002501 | 0.6014 | 0.6077 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.459 | 1.462 | 0.01423 | 1.446 | 1.481 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6471 | 0.6303 | 0.04275 | 0.5717 | 0.672 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6152 | 0.6156 | 0.003245 | 0.6115 | 0.6204 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.48 | 1.478 | 0.01148 | 1.464 | 1.493 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.839 | 1.876 | 0.1438 | 1.727 | 2.111 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7191 | 0.7627 | 0.1033 | 0.6709 | 0.8961 |
| loss=0.05 | core | stale_pct (%) | 5 | 5.002 | 4.914 | 0.5477 | 4.341 | 5.715 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6222 | 0.6241 | 0.005636 | 0.6194 | 0.6334 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.497 | 1.495 | 0.01637 | 1.473 | 1.516 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.781 | 1.826 | 0.116 | 1.719 | 2.012 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8622 | 0.9287 | 0.1731 | 0.7771 | 1.191 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.508 | 9.356 | 0.8559 | 7.93 | 10.23 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
