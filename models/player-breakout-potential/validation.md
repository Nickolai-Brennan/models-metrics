# Validation, troubleshooting, optimization
Version 0.1.0-research — empirical archive-proxy evaluation only. **Full intended model validation pending; research draft approved.**

## Requirements and pre-test criteria
User selected 30/90/180-day predictions, prospects/qualifiers/rookies/first-five-season pros, skill and competitive outcomes, underrated peer-exceeding skill, and physical plus competitive/mental growth. Draft allowed when verified inputs insufficient. Provisional exploratory acceptance: exact arithmetic/eligibility and no future feature leakage on controlled tests; selected holdout Brier strictly below constant, no worse than recent-only comparator, top-decile lift >1, at least 20 positives. No claim of statistical significance: correlated snapshots, limited player counts, no verified population or true SG adjustment.

## Actual data audit
2015–2022 authorized event archive: 36,864 player-events, 333 source event IDs. Quarantined both members of 21 duplicate keys (42 rows); no key/date invalids. Missing SG: 7,684; component reconciliation mismatches >0.05: 561 among nonmissing; invalid round count (not 2–4): 317; unknown finish: 7,995. These overlap, do not sum. Usable 28,268 rows, 482 IDs and 246 events. 1,490 eligible monthly snapshots, 77 proxy IDs; 665, 892, 1,055 fully observed targets for 30/90/180 respectively before split embargo. Only 2017+ first-observed players after two-season washout; cannot verify career stage. Data is old, partial, non-point-in-time. Archive's latest event 2022-06-05. No 2026 production ranking.

## Actual chronological results
Source digest, performance metrics and validation selection, coverage, coefficient summaries in examples/historical_evaluation.json. A lower Brier score is better (mean squared probability error); AUROC discrimination, top-decile lift = observed positive rate in top ceil(10%) predicted rows / overall holdout rate. Compared fixed recent and expanded logistic candidates; choose on validation only, refit on train+validation. Constant uses training+validation prevalence, not future prevalence.

| Target / horizon | Train | Val | Test | Positives | Selected | Constant Brier | Selected Brier | AUROC | Lift | Gate |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| SG 30d | 101 | 303 | 261 | 75 | Recent | .2070 | .1916 | .663 | 2.19 | Pass |
| Top25 30d | 101 | 303 | 261 | 76 | Recent | .2075 | .2037 | .600 | 1.53 | Pass |
| SG 90d | 124 | 385 | 326 | 63 | Recent | .1567 | .1277 | .762 | 3.61 | Pass |
| Top25 90d | 124 | 385 | 326 | 45 | Expanded | .1220 | .1462 | .520 | 1.32 | **Fail** |
| SG 180d | 115 | 391 | 325 | 47 | Recent | .1243 | .0885 | .847 | 4.82 | Pass |
| Top25 180d | 115 | 391 | 325 | 35 | Recent | .0991 | .0946 | .681 | 2.81 | Pass |

Holdout distinct players 50/49/44 per horizon (not independent snapshots). 5/6 provisional gates pass, but selected expanded model fails 90d results and expanded candidates do not improve holdout Brier over recent at any horizon. This sample does not demonstrate incremental value of hidden skill candidates. Future activity conditional; selection/censoring biases possible. Do not deploy 90d results model; do not retune based on this holdout and label it validation. Retain failures. Top-decile lift is descriptive, not betting advice, probability or guarantee.

## Troubleshooting / improvement record
| Iteration | Issue and diagnosis | Action | Actual result / decision |
|---|---|---|---|
| Data intake | Source contains both player id and player display name; initial rename produced duplicate column error | Drop name before renaming ID, then quarantine conflicting event-player rows | Evaluation runs; 42 rows quarantined |
| Data quality | Conflicting results, missing categories and non-additive SG | Strict complete-case coverage with tolerance 0.05, recognized finishes and 2–4 rounds | 28,268 / 36,864 retained; no imputed raw SG values |
| Candidate design | More signals could overfit; recent comparator essential | Fixed regularized logistic with 5 basic vs 26 total expanded features, pick by validation Brier | Recent selected 5/6; expanded 90d results selected on validation but fails holdout. Not promoted |
| Leakage regression | Initial synthetic no-future-feature test failed on dtype only (float vs int for all-zero dependence) | Make zero constants floating point; no change in numeric results | 11/11 tests pass; rerun aggregate evaluation byte-identical |
| Deployment gate | Verified prospects/qualifiers/rookies, field strengths, ranks, physical and behavioral data missing | Scope narrowed to archive-proxy test, draft status, future data checklist | No live forecasts, no claim of predictive validity for intended cohort |

Commands actually executed (Python 3.12, numpy 2.3.5, pandas 2.2.3, sklearn 1.8.0):
```text
python -m unittest discover -s tests -v
Ran 11 tests in 0.339s
OK
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python implementation/model.py <authorized-file> --output /tmp/bpm-repeat.json
cmp examples/historical_evaluation.json /tmp/bpm-repeat.json
exit 0
```
Tests: name collision, duplicate quarantine, SG mismatch, missing data, hand-calculated labels, no future leakage, left/right censor, round-weighted mean, metrics, missing required column, rank tie. Independent synthetic fixture verifies actual expected target values and Brier by hand. Repeated output byte-identical after dtype-only fix; no holdout tuning. No empirical bootstrap CIs, no cohort-specific calibration, no point-in-time verification.

## Blocking validation and follow-up
1. Map archive identifiers and fix 21 conflicting keys from authoritative source; reconcile actual category measured-round counts, SG reference and results, full event participation. Add newer complete archive; hold out a genuinely unseen later period.
2. Acquire verified pro debut and rookie/qualification path, WAGR/college results, cross-tour reference and actual point-in-time OWGR snapshots.
3. Collect versioned shot, physical and context data with standardized units and shot order; build behavior proxies with context and coverage. Confirm no direct mental-state interpretation.
4. Train separate prospect and verified early-pro cohorts, compare simple baseline against grouped features via temporal validation; tune only outside untouched holdout.
5. Evaluate activity/coverage censoring, class prevalence, Brier reliability curves, calibration, PR-AUC, lift, player-and-date-cluster confidence intervals, cohort-specific performance, physical/behavior ablation, and thresholds. Require sufficient positive cases per subgroup and review calibration. Do not claim live performance or real probabilities until these checks pass.
