# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261220T173405Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6054 | 0.6058 | 0.001165 | 0.6043 | 0.6072 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.458 | 1.462 | 0.01309 | 1.448 | 1.481 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6536 | 0.6328 | 0.04339 | 0.5746 | 0.6736 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6137 | 0.6162 | 0.005475 | 0.6122 | 0.6254 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.48 | 1.481 | 0.0156 | 1.466 | 1.504 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.888 | 1.896 | 0.1426 | 1.73 | 2.111 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7181 | 0.7651 | 0.1006 | 0.6801 | 0.897 |
| loss=0.05 | core | stale_pct (%) | 5 | 5.002 | 4.914 | 0.5342 | 4.342 | 5.671 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6232 | 0.6242 | 0.004061 | 0.62 | 0.6308 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.495 | 1.495 | 0.01965 | 1.475 | 1.525 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.783 | 1.814 | 0.1349 | 1.649 | 2.012 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8595 | 0.9229 | 0.1712 | 0.7659 | 1.179 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.637 | 9.378 | 0.8705 | 7.923 | 10.26 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
