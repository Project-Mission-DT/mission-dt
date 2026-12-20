# X0-E3 over 5 sessions: Position fidelity under random message loss (E3 of Paper 1)

Each value is one session's median of its included trials. The half-width is that of the 99% prediction interval for one new session (the regression check of ADR 0004 uses the larger of it and the floor).

## Sessions

| Run | Started (UTC) | Commit | Uncommitted | Quick | Trials ok | Failed | Limit failures |
|---|---|---|---|---|---|---|---|
| 20261220T173405Z | 2026-12-20T17:34:05+00:00 | 75388e0 | no | no | 15 | 0 | 0 |
| 20261220T183208Z | 2026-12-20T18:32:08+00:00 | 75388e0 | no | no | 15 | 0 | 0 |
| 20261220T193007Z | 2026-12-20T19:30:07+00:00 | 75388e0 | no | no | 15 | 0 | 0 |
| 20261220T202807Z | 2026-12-20T20:28:07+00:00 | 75388e0 | no | no | 15 | 0 | 0 |
| 20261220T212608Z | 2026-12-20T21:26:08+00:00 | 75388e0 | no | no | 15 | 0 | 0 |

## Metrics

| Configuration | Method | Metric | k | Mean | SD | CV | Min | Max | Half-width | Floor |
|---|---|---|---|---|---|---|---|---|---|---|
| loss=0.05 | core | hdg_rmse_deg (deg) | 5 | 0.7167 | 0.004222 | 0.6% | 0.7122 | 0.7209 | 0.02129 | 0.5 |
| loss=0.05 | core | observed_loss | 5 | 0.05243 | 0 | 0.0% | 0.05243 | 0.05243 | 0 | 0 |
| loss=0.05 | core | pos_max_stale_m (m) | 5 | 1.866 | 0.02912 | 1.6% | 1.833 | 1.888 | 0.1469 | 0.05 |
| loss=0.05 | core | pos_p99_m (m) | 5 | 1.482 | 0.004872 | 0.3% | 1.477 | 1.489 | 0.02457 | 0.05 |
| loss=0.05 | core | pos_rmse_m (m) | 5 | 0.6152 | 0.002068 | 0.3% | 0.6127 | 0.6175 | 0.01043 | 0.05 |
| loss=0.05 | core | stale_pct (%) | 5 | 4.965 | 0.03714 | 0.7% | 4.927 | 5.004 | 0.1873 | 1 |
| loss=0.0 | core | hdg_rmse_deg (deg) | 5 | 0.6524 | 0.002958 | 0.5% | 0.6472 | 0.6546 | 0.01492 | 0.5 |
| loss=0.0 | core | observed_loss | 5 | 0 | 0 | - | 0 | 0 | 0 | 0 |
| loss=0.0 | core | pos_max_stale_m (m) | 5 | 0 | 0 | - | 0 | 0 | 0 | 0.05 |
| loss=0.0 | core | pos_p99_m (m) | 5 | 1.463 | 0.003926 | 0.3% | 1.458 | 1.467 | 0.0198 | 0.05 |
| loss=0.0 | core | pos_rmse_m (m) | 5 | 0.6056 | 0.0005587 | 0.1% | 0.6049 | 0.6062 | 0.002818 | 0.05 |
| loss=0.0 | core | stale_pct (%) | 5 | 0 | 0 | - | 0 | 0 | 0 | 1 |
| loss=0.1 | core | hdg_rmse_deg (deg) | 5 | 0.8644 | 0.005025 | 0.6% | 0.8595 | 0.8729 | 0.02534 | 0.5 |
| loss=0.1 | core | observed_loss | 5 | 0.1011 | 0 | 0.0% | 0.1011 | 0.1011 | 0 | 0 |
| loss=0.1 | core | pos_max_stale_m (m) | 5 | 1.801 | 0.03672 | 2.0% | 1.781 | 1.867 | 0.1852 | 0.05 |
| loss=0.1 | core | pos_p99_m (m) | 5 | 1.495 | 0.005837 | 0.4% | 1.486 | 1.501 | 0.02944 | 0.05 |
| loss=0.1 | core | pos_rmse_m (m) | 5 | 0.6232 | 0.002011 | 0.3% | 0.6214 | 0.6265 | 0.01014 | 0.05 |
| loss=0.1 | core | stale_pct (%) | 5 | 9.559 | 0.07003 | 0.7% | 9.5 | 9.637 | 0.3532 | 1 |
