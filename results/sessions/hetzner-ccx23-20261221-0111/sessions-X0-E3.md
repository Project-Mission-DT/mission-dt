# X0-E3 over 10 sessions: Position fidelity under random message loss (E3 of Paper 1)

Each value is one session's median of its included trials. The half-width is that of the 99% prediction interval for one new session (the regression check of ADR 0004 uses the larger of it and the floor).

## Sessions

| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok | Failed | Limit failures |
|---|---|---|---|---|---|---|---|
| 20261221T014835Z | 2026-12-21T01:48:35+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T024605Z | 2026-12-21T02:46:05+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T034341Z | 2026-12-21T03:43:41+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T044111Z | 2026-12-21T04:41:11+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T053848Z | 2026-12-21T05:38:48+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T063621Z | 2026-12-21T06:36:21+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T073352Z | 2026-12-21T07:33:52+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T083130Z | 2026-12-21T08:31:30+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T092901Z | 2026-12-21T09:29:01+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T102632Z | 2026-12-21T10:26:32+00:00 | 5275d94 | no | no | 15 | 0 | 0 |

## Metrics

| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max | Half-width | Floor |
|---|---|---|---|---|---|---|---|---|---|---|
| loss=0.05 | core | hdg_rmse_deg (deg) | 10 | 0.7149 | 0.004639 | 0.6% | 0.7095 | 0.722 | 0.01581 | 0.5 |
| loss=0.05 | core | observed_loss | 10 | 0.05243 | 0 | 0.0% | 0.05243 | 0.05243 | 0 | 0 |
| loss=0.05 | core | pos_max_stale_m (m) | 10 | 1.844 | 0.02195 | 1.2% | 1.831 | 1.887 | 0.07481 | 0.2 |
| loss=0.05 | core | pos_p99_m (m) | 10 | 1.48 | 0.003023 | 0.2% | 1.477 | 1.485 | 0.0103 | 0.05 |
| loss=0.05 | core | pos_rmse_m (m) | 10 | 0.6145 | 0.001576 | 0.3% | 0.612 | 0.6176 | 0.005373 | 0.05 |
| loss=0.05 | core | stale_pct (%) | 10 | 4.992 | 0.03305 | 0.7% | 4.925 | 5.046 | 0.1126 | 1 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 10 | 0.6481 | 0.003289 | 0.5% | 0.6452 | 0.6546 | 0.01121 | 0.5 |
| loss=0.0 | core | observed_loss | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| loss=0.0 | core | pos_max_stale_m (m) | 10 | 0 | 0 | - | 0 | 0 | 0 | 0.2 |
| loss=0.0 | core | pos_p99_m (m) | 10 | 1.458 | 0.002487 | 0.2% | 1.455 | 1.462 | 0.008476 | 0.05 |
| loss=0.0 | core | pos_rmse_m (m) | 10 | 0.6031 | 0.001613 | 0.3% | 0.6012 | 0.6059 | 0.005498 | 0.05 |
| loss=0.0 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 10 | 0.8639 | 0.001799 | 0.2% | 0.8621 | 0.868 | 0.006133 | 0.5 |
| loss=0.1 | core | observed_loss | 10 | 0.1011 | 0 | 0.0% | 0.1011 | 0.1011 | 0 | 0 |
| loss=0.1 | core | pos_max_stale_m (m) | 10 | 1.808 | 0.0382 | 2.1% | 1.779 | 1.867 | 0.1302 | 0.2 |
| loss=0.1 | core | pos_p99_m (m) | 10 | 1.492 | 0.004664 | 0.3% | 1.484 | 1.497 | 0.0159 | 0.05 |
| loss=0.1 | core | pos_rmse_m (m) | 10 | 0.6229 | 0.000756 | 0.1% | 0.6213 | 0.6239 | 0.002577 | 0.05 |
| loss=0.1 | core | stale_pct (%) | 10 | 9.538 | 0.04159 | 0.4% | 9.478 | 9.599 | 0.1417 | 1 |
