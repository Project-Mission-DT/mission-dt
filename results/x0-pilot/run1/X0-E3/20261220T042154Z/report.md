# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261220T042154Z
- Code: 3f394d52ea595b92b0c412bcdc9330be84993147 on p0-experiment-base with uncommitted changes
- Machine: Intel(R) Core(TM) i7-9700 CPU @ 3.00GHz, 8 logical CPUs (1 usable), Linux-6.18.58.1-microsoft-standard-WSL2-x86_64-with-glibc2.39, WSL
- Python: 3.13.18
- Packages: paho-mqtt 2.2.0, 21 installed (list in manifest.json)

## Rules declared before running

- Unit of analysis: one trial (one 30 s run with one seed); errors are averaged inside a trial, never pooled across trials.
- The loss draws come from the trial seed, so every method sees the same losses.
- Regression check against a baseline run: medians may not worsen by more than 20%.

## Trials

Evaluation trials planned 15: included 15, excluded 0, failed 0. Calibration trials: 0 (not summarised).


## Summaries (included evaluation trials; one value per trial)

| Configuration | Method | Metric | n | Median | Mean | SD | Min | Max |
|---|---|---|---|---|---|---|---|---|
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6033 | 0.6035 | 0.001732 | 0.6018 | 0.6056 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.458 | 1.458 | 0.01358 | 1.443 | 1.477 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6531 | 0.6275 | 0.04785 | 0.5648 | 0.6768 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6167 | 0.6158 | 0.003728 | 0.6108 | 0.6196 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.487 | 1.48 | 0.01387 | 1.465 | 1.494 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.837 | 1.878 | 0.1417 | 1.732 | 2.109 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7066 | 0.7625 | 0.108 | 0.6705 | 0.9074 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.965 | 4.906 | 0.5244 | 4.341 | 5.63 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6213 | 0.6237 | 0.005047 | 0.6199 | 0.6322 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.495 | 1.496 | 0.01783 | 1.477 | 1.524 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.784 | 1.829 | 0.1149 | 1.718 | 2.011 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8611 | 0.9266 | 0.1673 | 0.7768 | 1.178 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.516 | 9.381 | 0.8502 | 7.968 | 10.27 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
