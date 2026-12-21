# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T022249Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6049 | 0.6051 | 0.002092 | 0.6021 | 0.6072 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.457 | 1.461 | 0.01185 | 1.447 | 1.476 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6582 | 0.6307 | 0.04694 | 0.5705 | 0.6714 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6142 | 0.6152 | 0.00367 | 0.6108 | 0.6209 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.485 | 1.479 | 0.01404 | 1.461 | 1.493 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.836 | 1.876 | 0.1418 | 1.732 | 2.11 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.712 | 0.7639 | 0.113 | 0.6697 | 0.9185 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.931 | 4.913 | 0.5652 | 4.335 | 5.755 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6228 | 0.6254 | 0.005295 | 0.6204 | 0.6313 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.499 | 1.497 | 0.01555 | 1.475 | 1.516 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.862 | 2.195 | 0.7939 | 1.718 | 3.602 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8619 | 0.9202 | 0.1548 | 0.7755 | 1.141 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.478 | 9.347 | 0.8343 | 7.968 | 10.23 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
