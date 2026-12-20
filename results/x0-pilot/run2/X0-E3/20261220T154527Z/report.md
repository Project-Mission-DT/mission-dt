# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261220T154527Z
- Code: 8325546ea645303c6210004401abf6fe35f95521 on p0-experiment-base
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6043 | 0.6042 | 0.00323 | 0.6009 | 0.6085 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.455 | 1.46 | 0.0152 | 1.443 | 1.481 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.653 | 0.6257 | 0.04589 | 0.564 | 0.663 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6149 | 0.6176 | 0.004988 | 0.6127 | 0.6248 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.486 | 1.486 | 0.01362 | 1.466 | 1.505 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.885 | 1.895 | 0.1433 | 1.733 | 2.112 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7189 | 0.7617 | 0.09551 | 0.6814 | 0.8898 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.969 | 4.933 | 0.5915 | 4.342 | 5.836 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6252 | 0.6265 | 0.005235 | 0.6199 | 0.632 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.503 | 1.501 | 0.01871 | 1.474 | 1.526 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.863 | 2.195 | 0.7939 | 1.719 | 3.602 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8642 | 0.9308 | 0.1651 | 0.791 | 1.182 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.52 | 9.378 | 0.8268 | 8.01 | 10.24 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
