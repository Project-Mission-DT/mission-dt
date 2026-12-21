# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T061500Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6061 | 0.6065 | 0.001402 | 0.6047 | 0.6083 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.464 | 1.464 | 0.01346 | 1.447 | 1.482 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6562 | 0.6308 | 0.04555 | 0.5744 | 0.6725 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.614 | 0.6158 | 0.004922 | 0.6118 | 0.6242 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.48 | 1.481 | 0.01526 | 1.466 | 1.505 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.888 | 1.895 | 0.1442 | 1.725 | 2.111 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7307 | 0.7661 | 0.09661 | 0.669 | 0.8963 |
| loss=0.05 | core | stale_pct (%) | 5 | 5.002 | 4.923 | 0.5615 | 4.337 | 5.752 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.623 | 0.624 | 0.004757 | 0.6202 | 0.6317 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.491 | 1.494 | 0.01604 | 1.476 | 1.519 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.781 | 1.83 | 0.1151 | 1.722 | 2.014 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8632 | 0.9191 | 0.1556 | 0.7761 | 1.144 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.504 | 9.347 | 0.8336 | 7.972 | 10.23 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
