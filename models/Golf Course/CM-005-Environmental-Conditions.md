# CM-005 — Environmental Conditions

Status: design specification; not empirically calibrated. Version: 0.1.0.

## Purpose
Measure environmental conditions within GolfDB+ Course Intelligence.

## Inputs
Turf records, weather, course setup and scoring.

## Formula register
### F271
Turf similarity: Gower or categorical similarity.

### F272
Grass effect: hierarchical regression controlling for player and event.

### F273
Climate similarity: standardized quarterly climate vectors.

### F274
Wind vulnerability: wind vector projected onto hole bearing.

### F275
Environmental response: regression of scoring on wind, temperature, rainfall, firmness, humidity and green speed.

## Model rules
Preserve units, source provenance, architecture version and measurement coverage. Fit parameters on training data only.

## Outputs
course_turf_attributes, course_climate_baseline, hole_wind_exposure, event_course_conditions, environmental_response_coefficients.

## Validation
Check input identity, units, missingness, coverage and reproducibility. Validate against independent reference measurements or held-out events as applicable. Never treat missing values as zero. Record model and baseline versions, sample size and uncertainty.

## Implementation
Python statistical/spatial engine; PostgreSQL/PostGIS storage; GraphQL read layer. No production execution is claimed.
