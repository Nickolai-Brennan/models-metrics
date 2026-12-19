# Validation, results and release decision
32/32 unit/integration tests passed with Python 3.12. Tests cover equal ranks/ties, insufficient date support, stationary and linear/quadratic trajectories, date leakage, same-day grouping, conflicting keys, independent masks, forward persistence, future coverage and ceiling, horizon spacing, time splits, tied nomination, proper scores and bootstrap differences.
## Reused archival diagnostic (not fresh validation)
Source 2015–2022, monthly proxy cohort 2017–2022, 1,764 snapshots/84 IDs. SG eligible 1,458; finish eligible 1,554 (7 ceiling-limited). Candidate choice by pre-2021 validation Brier; later reused 2021–2022 diagnostics are not a new holdout. Label crossing boundaries purged. Brier smaller is better.
| Target | Horizon | n | Positive | Constant | Chosen | Level only | Validation choice |
|---|---:|---:|---:|---:|---:|---:|---|
| SG | 30 | 306 | 47 | .1311 | .1262 | .1262 | level |
| SG | 90 | 400 | 43 | .0963 | .0936 | .0936 | level |
| SG | 180 | 359 | 32 | .0820 | .0711 | .0691 | trajectory |
| Finish | 30 | 313 | 80 | .1916 | .1897 | .1897 | level |
| Finish | 90 | 412 | 52 | .1107 | .1116 | .1116 | level |
| Finish | 180 | 367 | 30 | .0756 | .0760 | .0760 | level |
Positive rows are correlated: 180-day SG has only 16 unique positive player IDs, and horizon-spaced sensitivity only two forecast dates. Paired player-cluster bootstrap for 180-day trajectory minus level Brier difference +.00205, exploratory 95% interval [-.00100,+.00486]. This does not establish incremental value; no complex model promoted. The 30-day hidden candidate is worse than level (+.01231, interval [.00574,.01969]). Other intervals and proper score/calibration/lift diagnostics are in JSON; player clustering does not model common event or time shocks.
Legacy difference label on same eval rows vs stricter label: SG 30d 28.10% vs 15.36%; 90d 19.00% vs 10.75%; 180d 14.48% vs 8.91%. Different definitions, so do not compare old/new Brier or claim stricter is true skill growth.
## Release gates
PASS: code tests and rerunnable aggregate diagnostics. FAIL/OPEN: untouched out-of-time holdout; real prospect identity/cross-tour common-reference SG; independent ranking outcomes; physical and behavior measurement; calibration; cohort representation and selection biases. No predictive superiority established. Freeze v0.2 as research. Preregister baseline and model candidates, collect later data and verify timestamps. Predefine minimum distinct positive player/date clusters via precision/power analysis, assess by cohort, compare constant/level against trajectory/hidden with paired player and temporal-block uncertainty. Require meaningful Brier improvement with CI, calibration and lift, across each intended horizon and cohort. Test once on untouched development-external data; do not optimize on it. If failed, remain research and reserve another period.
