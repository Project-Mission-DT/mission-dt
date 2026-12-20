# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261220T183208Z
- Code: 75388e03cc3806785c602b5d520881977bdc652d on p0-experiment-base
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 30 s run with one seed); errors are averaged inside a trial, never pooled across trials.
- The loss draws come from the trial seed, so every method sees the same losses.
- Regression check against baseline sessions (ADR 0004): the session median of a directed metric may not exceed the 95% prediction bound of one new session, and never counts below its floor.

## Trials

Evaluation trials planned 15: included 15, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6049 | 0.6042 | 0.001721 | 0.6016 | 0.6057 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.462 | 1.463 | 0.01289 | 1.445 | 1.48 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6546 | 0.6257 | 0.04999 | 0.5633 | 0.6745 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6152 | 0.617 | 0.005143 | 0.6138 | 0.6261 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.477 | 1.482 | 0.01532 | 1.468 | 1.507 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.885 | 1.896 | 0.1428 | 1.731 | 2.112 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7123 | 0.7569 | 0.09966 | 0.6691 | 0.8904 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.927 | 4.912 | 0.5631 | 4.337 | 5.75 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6214 | 0.624 | 0.006324 | 0.6204 | 0.6353 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.486 | 1.492 | 0.01362 | 1.48 | 1.515 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.789 | 1.816 | 0.1327 | 1.652 | 2.011 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8729 | 0.9191 | 0.1539 | 0.7749 | 1.145 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.5 | 9.37 | 0.8691 | 7.923 | 10.27 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
