# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T102632Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6043 | 0.6045 | 0.003696 | 0.6006 | 0.6102 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.461 | 1.463 | 0.01436 | 1.443 | 1.48 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6476 | 0.6269 | 0.04676 | 0.565 | 0.6674 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6145 | 0.6159 | 0.002904 | 0.6133 | 0.6199 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.479 | 1.483 | 0.01612 | 1.469 | 1.508 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.833 | 1.875 | 0.1418 | 1.73 | 2.107 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7198 | 0.762 | 0.1068 | 0.666 | 0.9098 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.965 | 4.896 | 0.5826 | 4.292 | 5.713 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6224 | 0.6239 | 0.004839 | 0.6196 | 0.6321 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.486 | 1.494 | 0.01833 | 1.48 | 1.524 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.787 | 1.816 | 0.1355 | 1.646 | 2.014 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.868 | 0.921 | 0.1566 | 0.7762 | 1.147 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.512 | 9.363 | 0.8682 | 7.923 | 10.27 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
