# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261220T212608Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6061 | 0.6065 | 0.001888 | 0.6047 | 0.6086 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.46 | 1.464 | 0.01436 | 1.447 | 1.486 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6538 | 0.6281 | 0.04868 | 0.5631 | 0.6718 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6175 | 0.6174 | 0.002417 | 0.6149 | 0.6211 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.486 | 1.487 | 0.01324 | 1.469 | 1.506 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.833 | 1.875 | 0.143 | 1.729 | 2.111 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7203 | 0.7676 | 0.1105 | 0.6706 | 0.9192 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.931 | 4.909 | 0.5491 | 4.339 | 5.715 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6232 | 0.6245 | 0.004156 | 0.6201 | 0.63 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.496 | 1.498 | 0.01892 | 1.476 | 1.525 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.781 | 1.828 | 0.1163 | 1.718 | 2.014 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8638 | 0.917 | 0.1581 | 0.7651 | 1.145 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.633 | 9.394 | 0.8535 | 7.965 | 10.26 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
