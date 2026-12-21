# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T063621Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6015 | 0.602 | 0.002026 | 0.5992 | 0.6046 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.456 | 1.457 | 0.01227 | 1.442 | 1.474 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6537 | 0.6273 | 0.0477 | 0.5634 | 0.6679 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6143 | 0.6143 | 0.002615 | 0.6104 | 0.6178 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.482 | 1.484 | 0.01595 | 1.462 | 1.505 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.834 | 2.045 | 0.514 | 1.73 | 2.958 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7192 | 0.7638 | 0.09934 | 0.6795 | 0.9013 |
| loss=0.05 | core | stale_pct (%) | 5 | 5.002 | 4.989 | 0.7243 | 4.344 | 6.13 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6227 | 0.6245 | 0.004332 | 0.6203 | 0.63 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.497 | 1.496 | 0.01579 | 1.477 | 1.519 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.86 | 2.195 | 0.7934 | 1.72 | 3.601 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8648 | 0.9294 | 0.171 | 0.7767 | 1.19 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.562 | 9.421 | 0.8414 | 8.01 | 10.27 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
