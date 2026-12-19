# Validation
## Status
Formula checks passed on synthetic fixtures. Empirical validation remains pending. No final publication or player ranking is justified.

## Checks
Run `python3 -m unittest discover -s tests -v` from this folder. Seven tests passed covering the independently calculated 76.5 example, boundaries, missingness, midrank, invalid inputs, bounds and monotonicity.

## Evidence audit
29 social records cover 18 players, including 17 Instagram and 8 X follower records. One identity conflict and two dated historical records require review. Ten evidence records include 3 endorsements, 5 attendance records and 2 qualitative gallery records. Recognition survey data are absent. Counts describe the supplied files, not an exhaustive census.

## Improvement and remaining work
The initial simple weighted sum could imply missing values are zero. The reference implementation requires component coverage and returns null below the minimum. Tests confirm missing-data behavior. Renormalization can change rankings across different coverage patterns, so compare like coverage only.

Collect at least 30 comparable players per metric, verify identities and source windows, and obtain independent recognition and player-level gallery observations. Freeze a representative calibration sample and a separate evaluation sample. Compare tier agreement with independent surveys, assess rank stability and weight sensitivity, and review subgroup coverage. Thresholds and acceptance criteria must be agreed before final evaluation. No empirical test has been run on a representative holdout.
