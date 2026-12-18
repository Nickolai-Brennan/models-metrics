# CM-007 — Course Correlation

Status: design specification; not empirically calibrated. Version: 0.1.0.

## Purpose
Measure course correlation within GolfDB+ Course Intelligence.

## Inputs
Historical player-event SG, architecture, weather, pre-event ability.

## Formula register
### F281
Architecture associations: Pearson and Spearman correlation.

### F282
Player success: partial correlation controlling for ability and setup.

### F283
Scoring difficulty: multivariate regression with interactions.

### F284
Performance similarity: correlation of player residuals across courses.

### F285
Transfer: out-of-sample regression predicting target course performance.

## Model rules
Residual = observed SG - pre-event expected SG. Use player/course/event controls, clustered uncertainty, multiple-testing correction and time-held-out validation. Associations are not causal.

## Outputs
course_trait_correlations, course_skill_coefficients, course_performance_residuals, course_transfer_results.

## Validation
Check input identity, units, missingness, coverage and reproducibility. Validate against independent reference measurements or held-out events as applicable. Never treat missing values as zero. Record model and baseline versions, sample size and uncertainty.

## Implementation
Python statistical/spatial engine; PostgreSQL/PostGIS storage; GraphQL read layer. No production execution is claimed.
