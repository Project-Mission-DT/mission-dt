# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T051700Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6033 | 0.6047 | 0.003164 | 0.6019 | 0.6092 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.456 | 1.459 | 0.0143 | 1.444 | 1.478 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6609 | 0.6311 | 0.05126 | 0.5627 | 0.6714 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6173 | 0.6164 | 0.003951 | 0.611 | 0.6213 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.486 | 1.487 | 0.01808 | 1.461 | 1.512 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.887 | 1.92 | 0.1603 | 1.728 | 2.11 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7208 | 0.7611 | 0.1022 | 0.6703 | 0.9001 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.962 | 4.922 | 0.564 | 4.335 | 5.752 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6231 | 0.624 | 0.004261 | 0.6205 | 0.631 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.493 | 1.493 | 0.02127 | 1.468 | 1.525 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.782 | 1.814 | 0.135 | 1.648 | 2.013 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8669 | 0.9279 | 0.1686 | 0.7763 | 1.178 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.474 | 9.35 | 0.8581 | 7.923 | 10.23 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
