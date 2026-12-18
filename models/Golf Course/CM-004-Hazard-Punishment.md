# CM-004 — Hazard Punishment

Status: design specification; not empirically calibrated. Version: 0.1.0.

## Purpose
Measure hazard punishment within GolfDB+ Course Intelligence.

## Inputs
Hazard polygons, lies, penalties, remaining strokes, player ability.

## Formula register
### F266
Bunker exposure: density and shot intersection probability.

### F267
Water exposure: penalty probability by shot direction and distance.

### F268
Tree obstruction: visible recovery corridor fraction.

### F269
Boundary exposure: probability of out-of-bounds.

### F270
Hazard cost: E[remaining strokes | hazard,X] - E[remaining strokes | reference,X].

## Model rules
Miss-hit punishment = sum over mutually exclusive outcomes of P(outcome | miss) * hazard cost. Include penalties once.

## Outputs
course_hazard_inventory, hole_hazard_exposure, hazard_scoring_baseline, hole_miss_punishment.

## Validation
Check input identity, units, missingness, coverage and reproducibility. Validate against independent reference measurements or held-out events as applicable. Never treat missing values as zero. Record model and baseline versions, sample size and uncertainty.

## Implementation
Python statistical/spatial engine; PostgreSQL/PostGIS storage; GraphQL read layer. No production execution is claimed.
