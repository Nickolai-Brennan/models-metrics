# CM-002 — Fairway Demand

Status: design specification; not empirically calibrated. Version: 0.1.0.

## Purpose
Measure fairway demand within GolfDB+ Course Intelligence.

## Inputs
Fairway polygons, tee positions, terrain, player shot dispersion.

## Formula register
### F256
Fairway width: perpendicular polygon cross-section every 25 yards.

### F257
Narrowing rate: change in width / change in distance.

### F258
Landing availability: integral of player dispersion density over fairway polygon.

### F259
Visibility: visible landing area / total landing area.

### F260
Driving demand: calibrated power and precision requirements.

## Model rules
Preserve units, source provenance, architecture version and measurement coverage. Fit parameters on training data only.

## Outputs
hole_fairway_profile, hole_driving_demands, player_hole_driving_fit.

## Validation
Check input identity, units, missingness, coverage and reproducibility. Validate against independent reference measurements or held-out events as applicable. Never treat missing values as zero. Record model and baseline versions, sample size and uncertainty.

## Implementation
Python statistical/spatial engine; PostgreSQL/PostGIS storage; GraphQL read layer. No production execution is claimed.
