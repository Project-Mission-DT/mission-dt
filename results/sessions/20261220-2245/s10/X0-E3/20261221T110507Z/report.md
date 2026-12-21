# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T110507Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6037 | 0.6037 | 0.001517 | 0.6015 | 0.6054 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.456 | 1.458 | 0.01079 | 1.444 | 1.472 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6545 | 0.6287 | 0.04461 | 0.5641 | 0.6633 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6174 | 0.6167 | 0.001811 | 0.614 | 0.6186 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.485 | 1.483 | 0.008337 | 1.469 | 1.489 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.838 | 1.875 | 0.1419 | 1.732 | 2.109 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7115 | 0.7616 | 0.1051 | 0.6711 | 0.8996 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.962 | 4.913 | 0.5506 | 4.339 | 5.715 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.621 | 0.6236 | 0.006124 | 0.6198 | 0.6344 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.487 | 1.49 | 0.01556 | 1.475 | 1.515 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.782 | 1.816 | 0.1335 | 1.652 | 2.012 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8624 | 0.9203 | 0.1566 | 0.7773 | 1.144 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.478 | 9.349 | 0.8655 | 7.923 | 10.28 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
