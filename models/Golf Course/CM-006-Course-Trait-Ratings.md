# CM-006 — Course Trait Ratings

Status: design specification; not empirically calibrated. Version: 0.1.0.

## Purpose
Measure course trait ratings within GolfDB+ Course Intelligence.

## Inputs
Verified geometry, shot outcomes, frozen reference distributions.

## Formula register
### F276
Power demand: normalized distance and forced carry.

### F277
Precision demand: normalized fairway and approach tolerance.

### F278
Recovery demand: hazard exposure and expected recovery cost.

### F279
Putting demand: slope, speed and putting outcomes.

### F280
Strategy demand: decision entropy and expected-value differences.

## Model rules
Rating = 100 * empirical CDF of oriented demand. Reverse width/area when smaller means harder. 24 traits: driving power, driving accuracy, forced carry, fairway narrowness, long iron, mid iron, short iron, approach precision, small green, green protection, green speed, green slope, green reading, putting distance control, short putt difficulty, scrambling, bunker recovery, rough punishment, tree obstruction, hazard exposure, wind exposure, elevation complexity, strategic complexity, miss-hit punishment. Separate difficulty composite: driving 15%, approach 20%, putting 15%, recovery 15%, strategy 10%, adjusted scoring 25%.

## Outputs
course_trait_ratings, hole_trait_ratings, course_difficulty_ratings, course_rating_baselines.

## Validation
Check input identity, units, missingness, coverage and reproducibility. Validate against independent reference measurements or held-out events as applicable. Never treat missing values as zero. Record model and baseline versions, sample size and uncertainty.

## Implementation
Python statistical/spatial engine; PostgreSQL/PostGIS storage; GraphQL read layer. No production execution is claimed.
