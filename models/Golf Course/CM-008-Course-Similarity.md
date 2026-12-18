# CM-008 — Course Similarity

Status: design specification; not empirically calibrated. Version: 0.1.0.

## Purpose
Measure course similarity within GolfDB+ Course Intelligence.

## Inputs
Versioned course fingerprints and reference scaling.

## Formula register
### F286
Architecture: weighted standardized Euclidean distance.

### F287
Skill demand: cosine similarity with defined zero-vector handling.

### F288
Hole matching: optimal assignment with unmatched-hole penalties.

### F289
Course families: hierarchical clustering.

### F290
Latent dimensions: PCA fitted on training cohort.

## Model rules
d² = sum(w*(za-zb)²)/sum(w); S = 100*exp(-d²/(2*tau²)). Overall CSS = weighted mean of dimension scores. Proposed weights: architecture 20, fairway 15, green 15, hazards 10, skills 20, scoring 10, turf 5, climate 5. Use categorical similarity for turf; publish coverage and retain every pair. Symmetry and self-similarity tests required.

## Outputs
course_similarity_pairs, hole_similarity_pairs, course_feature_vectors, course_similarity_rankings.

## Validation
Check input identity, units, missingness, coverage and reproducibility. Validate against independent reference measurements or held-out events as applicable. Never treat missing values as zero. Record model and baseline versions, sample size and uncertainty.

## Implementation
Python statistical/spatial engine; PostgreSQL/PostGIS storage; GraphQL read layer. No production execution is claimed.
