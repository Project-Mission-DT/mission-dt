# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T100704Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6054 | 0.6062 | 0.001297 | 0.605 | 0.6081 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.464 | 1.464 | 0.01216 | 1.449 | 1.481 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6537 | 0.631 | 0.04467 | 0.577 | 0.6734 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6158 | 0.6165 | 0.005049 | 0.6115 | 0.6242 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.486 | 1.485 | 0.01384 | 1.467 | 1.504 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.887 | 1.894 | 0.1429 | 1.727 | 2.108 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7312 | 0.7656 | 0.09864 | 0.6781 | 0.9006 |
| loss=0.05 | core | stale_pct (%) | 5 | 5.004 | 4.916 | 0.5446 | 4.342 | 5.711 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6258 | 0.626 | 0.003276 | 0.6215 | 0.6308 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.498 | 1.499 | 0.01729 | 1.477 | 1.525 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.784 | 1.828 | 0.1143 | 1.722 | 2.012 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.858 | 0.9201 | 0.1547 | 0.7764 | 1.145 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.554 | 9.387 | 0.8612 | 7.933 | 10.23 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
