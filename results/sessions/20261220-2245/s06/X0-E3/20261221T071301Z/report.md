# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T071301Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.603 | 0.603 | 0.001923 | 0.5999 | 0.6048 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.458 | 1.459 | 0.01455 | 1.442 | 1.48 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6458 | 0.6236 | 0.04825 | 0.5635 | 0.6728 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.618 | 0.617 | 0.006667 | 0.6103 | 0.6267 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.485 | 1.486 | 0.01646 | 1.463 | 1.508 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.887 | 1.895 | 0.1434 | 1.726 | 2.109 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7194 | 0.7644 | 0.1052 | 0.6717 | 0.9002 |
| loss=0.05 | core | stale_pct (%) | 5 | 5.004 | 4.906 | 0.5342 | 4.337 | 5.674 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6247 | 0.6258 | 0.003738 | 0.6208 | 0.6299 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.497 | 1.497 | 0.01911 | 1.475 | 1.525 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.861 | 2.195 | 0.7939 | 1.719 | 3.601 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8638 | 0.9304 | 0.1709 | 0.7777 | 1.191 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.637 | 9.376 | 0.8786 | 7.891 | 10.23 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
