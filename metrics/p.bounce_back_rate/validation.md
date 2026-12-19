# Validation report — version 1.0.0, 2026-12-19

**Status:** VERIFIED for deterministic calculation and fixture behavior. PGA TOUR official-stat parity and GolfDB+ season-wide data reconciliation not yet run. This is not a fitted model and no predictive performance or psychological claim is made.

## Acceptance criteria and observed checks
Criteria: exact hand-derived counts and rational rank order; no cross-round transitions; correct split-tee sequence; 20-round eligibility; null on zero denominator, insufficient rounds or unavailable cohort; reject duplicates/invalid integer scores/invalid physical order; source scope/date filtering; input order invariance; independent SQL count match. Require all tests pass.

Executed:
```text
python -m unittest discover -s tests -v
Ran 15 tests in 0.158s
OK
cmp examples/expected_output.json /tmp/bounceback-output.json
(exit 0)
```

| Check | Observed |
|---|---|
| Hand fixture cohort | 5 players, 99 complete rounds, 1,782 scored holes; 4 qualified for rating |
| Counts | A 40/40; B 20/40; C 20/40; D 0/40; E 38/38 but insufficient rounds |
| Rate/rating | 100/100, 50/50, 50/50, 0/0, null/null |
| Physical playing sequence | True 18→1 transition detected for 10 valid split-tee rounds; naive physical-number sorting detects 0 |
| SQL reconciliation | Independently computed SQLite LEAD counts match every Python player |
| Boundaries & sample checks | 20-round boundary; zero opportunities; single-player cohort; sparse rating denominator; all-tied rating (50) passed |
| Input integrity | Duplicate rejection, invalid score and fractional score rejection, inconsistent sequence rejection; missing position/incomplete status exclusion passed |
| Scope and replay | Future date, other tour, reversed input and repeat-output checks passed |

## Improvement record
| Iteration | Evidence | Adjustment | Result |
|---|---|---|---|
| Initial | 11 tests passed; additional boundary cases identified | Add explicit split-tee 18→1 test, compare naive physical sort, exclude final actual hole | Naive 0 vs correct 10 recoveries in stress fixture |
| Hardened | Python int() can truncate a float; initial CSV-oriented parser accepted programmatic fractional values | Strict integer parser, explicit null field guard and fractional-input regression | Fractional input rejected; prior expected JSON unchanged |
| Final | Sparse/all-tied cohort and incomplete status need distinct checking | Added tests for cohort tie and incomplete status | 15/15 tests passed; all prior tests retained |

## Remaining gaps and limitations
The public PGA TOUR stat definition and one secondary scorecard transition support applicability. Neither is a full-season hole-level input. No full verified GolfDB+ 2026 hole data with actual play order was obtained from this project's authorized sources during this run. No live player ratings, official-stat reconciliation, coverage percentages for live records or causal/construct validity have been claimed.

Before live deployment: supply a complete authorized GolfDB+ player-round participation manifest plus official finalized hole records, reconcile keys and play order, compare count/rate to official stat for a sample and investigate documented denominator/qualification differences. Freeze the source version and eligible reference population. Quantify coverage and assess sensitivity to the provisional 20-opportunity rating threshold. If scorecard revisions arrive, create a new snapshot and retain old outputs.
