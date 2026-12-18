# CM-001 — Architecture

Status: design specification; not empirically calibrated. Version: 0.1.0.

## Purpose
Measure architecture within GolfDB+ Course Intelligence.

## Inputs
Versioned polygons, centerlines, projected CRS and elevation samples.

## Formula register
### F251
Terrain area: polygon area by surface type.

### F252
Routing diversity: 100(1 - resultant bearing vector length / n).

### F253
Dogleg severity: signed angle between routing segments.

### F254
Elevation complexity: sum of absolute elevation increments.

### F255
Architecture complexity: weighted normalized dogleg, elevation, hazard, fairway, green and routing features.

## Model rules
Proposed complexity weights: dogleg 20%, elevation 20%, hazards 20%, fairway 15%, green 15%, routing 10%. Retain directional entropy alongside circular variance.

## Outputs
course_architecture, hole_architecture, course_terrain_geometry, course_elevation_profile.

## Validation
Check input identity, units, missingness, coverage and reproducibility. Validate against independent reference measurements or held-out events as applicable. Never treat missing values as zero. Record model and baseline versions, sample size and uncertainty.

## Implementation
Python statistical/spatial engine; PostgreSQL/PostGIS storage; GraphQL read layer. No production execution is claimed.
