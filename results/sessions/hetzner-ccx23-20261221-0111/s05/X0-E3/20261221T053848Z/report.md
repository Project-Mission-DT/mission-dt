# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T053848Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6041 | 0.6045 | 0.003385 | 0.6 | 0.6093 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.459 | 1.461 | 0.01414 | 1.443 | 1.48 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6469 | 0.626 | 0.04706 | 0.562 | 0.6715 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6176 | 0.6175 | 0.004098 | 0.6127 | 0.6237 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.48 | 1.489 | 0.01407 | 1.477 | 1.505 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.887 | 1.899 | 0.1379 | 1.739 | 2.108 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7146 | 0.761 | 0.1016 | 0.6721 | 0.9006 |
| loss=0.05 | core | stale_pct (%) | 5 | 5.004 | 5.062 | 0.6269 | 4.335 | 6.044 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6239 | 0.625 | 0.004165 | 0.621 | 0.632 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.488 | 1.495 | 0.0168 | 1.478 | 1.519 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.788 | 1.816 | 0.1339 | 1.651 | 2.011 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8637 | 0.9197 | 0.1579 | 0.7766 | 1.147 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.504 | 9.376 | 0.8731 | 7.92 | 10.26 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
