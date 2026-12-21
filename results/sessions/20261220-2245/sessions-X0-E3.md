# X0-E3 over 10 sessions: Position fidelity under random message loss (E3 of Paper 1)

Each value is one session's median of its included trials. The half-width is that of the 99% prediction interval for one new session (the regression check of ADR 0004 uses the larger of it and the floor).

## Sessions

| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok | Failed | Limit failures |
|---|---|---|---|---|---|---|---|
| 20261221T022249Z | 2026-12-21T02:22:49+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T032053Z | 2026-12-21T03:20:53+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T041855Z | 2026-12-21T04:18:55+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T051700Z | 2026-12-21T05:17:00+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T061500Z | 2026-12-21T06:15:00+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T071301Z | 2026-12-21T07:13:01+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T081103Z | 2026-12-21T08:11:03+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T090904Z | 2026-12-21T09:09:04+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T100704Z | 2026-12-21T10:07:04+00:00 | 5275d94 | no | no | 15 | 0 | 0 |
| 20261221T110507Z | 2026-12-21T11:05:07+00:00 | 5275d94 | no | no | 15 | 0 | 0 |

## Metrics

| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max | Half-width | Floor |
|---|---|---|---|---|---|---|---|---|---|---|
| loss=0.05 | core | hdg_rmse_deg (deg) | 10 | 0.7203 | 0.006503 | 0.9% | 0.7115 | 0.7312 | 0.02217 | 0.5 |
| loss=0.05 | core | observed_loss | 10 | 0.05243 | 0 | 0.0% | 0.05243 | 0.05243 | 0 | 0 |
| loss=0.05 | core | pos_max_stale_m (m) | 10 | 1.862 | 0.02733 | 1.5% | 1.832 | 1.888 | 0.09315 | 0.2 |
| loss=0.05 | core | pos_p99_m (m) | 10 | 1.485 | 0.002945 | 0.2% | 1.48 | 1.489 | 0.01004 | 0.05 |
| loss=0.05 | core | pos_rmse_m (m) | 10 | 0.6164 | 0.001485 | 0.2% | 0.614 | 0.618 | 0.005063 | 0.05 |
| loss=0.05 | core | stale_pct (%) | 10 | 4.968 | 0.03383 | 0.7% | 4.923 | 5.004 | 0.1153 | 1 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 10 | 0.654 | 0.005641 | 0.9% | 0.6458 | 0.6619 | 0.01923 | 0.5 |
| loss=0.0 | core | observed_loss | 10 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| loss=0.0 | core | pos_max_stale_m (m) | 10 | 0 | 0 | - | 0 | 0 | 0 | 0.2 |
| loss=0.0 | core | pos_p99_m (m) | 10 | 1.459 | 0.003364 | 0.2% | 1.456 | 1.464 | 0.01147 | 0.05 |
| loss=0.0 | core | pos_rmse_m (m) | 10 | 0.6045 | 0.001088 | 0.2% | 0.603 | 0.6061 | 0.003709 | 0.05 |
| loss=0.0 | core | stale_pct (%) | 10 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 10 | 0.8628 | 0.002202 | 0.3% | 0.858 | 0.8669 | 0.007505 | 0.5 |
| loss=0.1 | core | observed_loss | 10 | 0.1011 | 0 | 0.0% | 0.1011 | 0.1011 | 0 | 0 |
| loss=0.1 | core | pos_max_stale_m (m) | 10 | 1.822 | 0.04235 | 2.3% | 1.781 | 1.866 | 0.1443 | 0.2 |
| loss=0.1 | core | pos_p99_m (m) | 10 | 1.496 | 0.005686 | 0.4% | 1.487 | 1.505 | 0.01938 | 0.05 |
| loss=0.1 | core | pos_rmse_m (m) | 10 | 0.6238 | 0.001714 | 0.3% | 0.621 | 0.6263 | 0.00584 | 0.05 |
| loss=0.1 | core | stale_pct (%) | 10 | 9.529 | 0.06063 | 0.6% | 9.474 | 9.637 | 0.2066 | 1 |
