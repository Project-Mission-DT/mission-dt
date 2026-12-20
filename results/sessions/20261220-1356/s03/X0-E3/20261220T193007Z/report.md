# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261220T193007Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6054 | 0.6046 | 0.002621 | 0.6011 | 0.6071 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.467 | 1.464 | 0.01348 | 1.447 | 1.482 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6472 | 0.6262 | 0.04712 | 0.5638 | 0.6745 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6171 | 0.6167 | 0.005528 | 0.6105 | 0.6249 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.489 | 1.482 | 0.01662 | 1.465 | 1.503 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.888 | 1.895 | 0.1422 | 1.729 | 2.108 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7209 | 0.7683 | 0.1047 | 0.6788 | 0.9048 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.962 | 4.916 | 0.5038 | 4.342 | 5.637 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6218 | 0.6237 | 0.004516 | 0.6204 | 0.6314 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.497 | 1.495 | 0.01449 | 1.476 | 1.515 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.787 | 1.829 | 0.1142 | 1.719 | 2.011 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8626 | 0.921 | 0.1543 | 0.7746 | 1.145 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.504 | 9.371 | 0.8416 | 7.978 | 10.26 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
