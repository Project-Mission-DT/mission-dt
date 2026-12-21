# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T032053Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.605 | 0.6037 | 0.003942 | 0.5991 | 0.6077 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.463 | 1.461 | 0.0124 | 1.443 | 1.474 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6619 | 0.6358 | 0.0462 | 0.5737 | 0.6725 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.617 | 0.6165 | 0.004408 | 0.6115 | 0.6211 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.488 | 1.483 | 0.01735 | 1.464 | 1.504 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.833 | 1.874 | 0.1431 | 1.727 | 2.109 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7209 | 0.7595 | 0.09832 | 0.6709 | 0.8871 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.923 | 4.89 | 0.5289 | 4.341 | 5.671 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6253 | 0.6268 | 0.004784 | 0.6213 | 0.6325 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.5 | 1.501 | 0.01744 | 1.477 | 1.525 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.863 | 2.181 | 0.8045 | 1.647 | 3.601 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8624 | 0.9172 | 0.1514 | 0.7733 | 1.132 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.52 | 9.362 | 0.8545 | 7.927 | 10.22 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
