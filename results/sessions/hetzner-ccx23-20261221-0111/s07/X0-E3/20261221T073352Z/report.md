# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T073352Z
- Code: 5275d94ede069c2502952453282cd4a0c4b56013 on main
- Machine: AMD EPYC-Milan Processor, 4 logical CPUs (1 usable), Linux-6.8.0-155-generic-x86_64-with-glibc2.39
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6059 | 0.6063 | 0.002789 | 0.6035 | 0.6109 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.458 | 1.463 | 0.01213 | 1.452 | 1.483 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6476 | 0.6268 | 0.04666 | 0.5639 | 0.6674 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6125 | 0.6113 | 0.005394 | 0.6049 | 0.6178 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.478 | 1.474 | 0.007179 | 1.461 | 1.478 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.831 | 1.876 | 0.1416 | 1.735 | 2.11 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.719 | 0.7617 | 0.1013 | 0.6705 | 0.9001 |
| loss=0.05 | core | stale_pct (%) | 5 | 5.004 | 4.921 | 0.5765 | 4.293 | 5.752 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6238 | 0.6261 | 0.005256 | 0.6209 | 0.6328 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.491 | 1.499 | 0.0206 | 1.476 | 1.526 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.867 | 2.183 | 0.8039 | 1.646 | 3.6 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8647 | 0.9205 | 0.154 | 0.7776 | 1.145 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.562 | 9.381 | 0.8653 | 7.927 | 10.23 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
