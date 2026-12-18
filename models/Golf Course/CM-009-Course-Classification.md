# CM-009 — Course Classification

Status: design specification; not empirically calibrated. Version: 0.1.0.

## Purpose
Measure course classification within GolfDB+ Course Intelligence.

## Inputs
Course fingerprints, architect labels, hole features.

## Formula register
### F291
Architecture families: unsupervised clustering.

### F292
Architect signatures: supervised classification with grouped validation.

### F293
Hole diversity: Shannon entropy and feature variance.

### F294
Strategic balance: normalized multidimensional balance.

### F295
Outliers: Isolation Forest.

## Model rules
Families: links, parkland, desert, mountain, coastal, heathland, stadium, strategic championship. Independent affinities need not sum to 100.

## Outputs
course_design_classification, course_architect_signatures, course_design_clusters, course_architecture_outliers.

## Validation
Check input identity, units, missingness, coverage and reproducibility. Validate against independent reference measurements or held-out events as applicable. Never treat missing values as zero. Record model and baseline versions, sample size and uncertainty.

## Implementation
Python statistical/spatial engine; PostgreSQL/PostGIS storage; GraphQL read layer. No production execution is claimed.
