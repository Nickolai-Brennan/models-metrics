# CM-010 — Player Course Compatibility

Status: design specification; not empirically calibrated. Version: 0.1.0.

## Purpose
Measure player course compatibility within GolfDB+ Course Intelligence.

## Inputs
Pre-event player ratings, historical residuals, similarity, event conditions.

## Formula register
### F296
Skill fit: demand-weighted ability adjusted for overall ability.

### F297
Similar-course transfer: similarity and effective-sample weighted residuals.

### F298
Preferences: hierarchical player-course effects.

### F299
Scoring projection: probabilistic regression with course conditions.

### F300
Event rankings: calibrated ensemble predictions.

## Model rules
Projection = baseline ability + architecture effect + similar-course transfer + environmental adjustment. Fit effects jointly to avoid double counting. Applications 296–300 are proposed additions.

## Outputs
player_course_fit, player_course_preferences, player_similar_course_results, player_course_projections, event_course_fit_rankings.

## Validation
Check input identity, units, missingness, coverage and reproducibility. Validate against independent reference measurements or held-out events as applicable. Never treat missing values as zero. Record model and baseline versions, sample size and uncertainty.

## Implementation
Python statistical/spatial engine; PostgreSQL/PostGIS storage; GraphQL read layer. No production execution is claimed.
