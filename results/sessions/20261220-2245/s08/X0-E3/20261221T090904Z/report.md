# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T090904Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6042 | 0.6028 | 0.002616 | 0.5995 | 0.6052 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.456 | 1.46 | 0.01381 | 1.443 | 1.478 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6539 | 0.6262 | 0.04129 | 0.5736 | 0.6591 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6175 | 0.6177 | 0.005026 | 0.6119 | 0.6252 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.489 | 1.488 | 0.01389 | 1.467 | 1.506 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.887 | 1.894 | 0.1426 | 1.727 | 2.107 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7186 | 0.7654 | 0.1022 | 0.6777 | 0.9003 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.962 | 4.906 | 0.5457 | 4.342 | 5.715 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6263 | 0.6273 | 0.004886 | 0.6206 | 0.633 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.505 | 1.5 | 0.015 | 1.476 | 1.515 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.866 | 2.197 | 0.7921 | 1.719 | 3.6 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.863 | 0.9191 | 0.1557 | 0.7774 | 1.144 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.504 | 9.379 | 0.8568 | 7.965 | 10.28 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
