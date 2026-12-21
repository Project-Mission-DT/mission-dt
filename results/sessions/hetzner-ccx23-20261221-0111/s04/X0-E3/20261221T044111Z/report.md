# X0-E3: Position fidelity under random message loss (E3 of Paper 1)

Question: Does dead reckoning keep the position error of Paper 1 under loss?

- Run: 20261221T044111Z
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
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6037 | 0.6036 | 0.002251 | 0.601 | 0.6064 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.456 | 1.459 | 0.01396 | 1.444 | 1.479 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6461 | 0.6252 | 0.04681 | 0.5635 | 0.6722 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | 0 | 0 | 0 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6155 | 0.6167 | 0.004035 | 0.6131 | 0.6231 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.477 | 1.482 | 0.013 | 1.469 | 1.502 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.834 | 1.874 | 0.1421 | 1.728 | 2.107 |
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7112 | 0.7558 | 0.1008 | 0.6705 | 0.8902 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.925 | 4.914 | 0.5639 | 4.341 | 5.755 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0.05116 | 0.00559 | 0.04494 | 0.0588 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6234 | 0.6247 | 0.005537 | 0.62 | 0.6342 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.497 | 1.494 | 0.01542 | 1.479 | 1.517 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.783 | 1.813 | 0.1344 | 1.647 | 2.011 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8622 | 0.917 | 0.155 | 0.7741 | 1.143 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.478 | 9.368 | 0.8703 | 7.923 | 10.26 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0.0982 | 0.007455 | 0.08502 | 0.1034 |

## Limits

- All declared limits hold.
