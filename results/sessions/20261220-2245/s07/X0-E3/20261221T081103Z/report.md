# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T081103Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6034 | 0.6041 | 0.003068 | 0.6012 | 0.6091 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.457 | 1.461 | 0.01463 | 1.444 | 1.481 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6478 | 0.6249 | 0.04659 | 0.5624 | 0.6638 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6177 | 0.6176 | 0.003181 | 0.6139 | 0.6225 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.484 | 1.488 | 0.01292 | 1.474 | 1.508 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.832 | 1.874 | 0.1436 | 1.726 | 2.11 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7192 | 0.7611 | 0.1018 | 0.6695 | 0.8901 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.925 | 4.899 | 0.5481 | 4.337 | 5.718 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6243 | 0.6252 | 0.005296 | 0.62 | 0.6307 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.488 | 1.496 | 0.02125 | 1.475 | 1.527 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.86 | 2.182 | 0.8042 | 1.652 | 3.601 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8636 | 0.9182 | 0.1566 | 0.7777 | 1.145 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.633 | 9.38 | 0.8662 | 7.92 | 10.23 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
