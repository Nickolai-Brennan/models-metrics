# GolfDB+ Course Intelligence — Part VI

Version 0.1.0 | Design stage | Applications 251–300

## Purpose
Build a mathematical fingerprint for each golf course beyond yardage, par, slope and course rating. Integrate architecture, TOURCAST observations, historical performance and environmental conditions.

## Model catalog
| ID | Specification | Applications |
|---|---|---|
| CM-001 | [Architecture](CM-001-Architecture.md) | 251–255 |
| CM-002 | [Fairway Demand](CM-002-Fairway-Demand.md) | 256–260 |
| CM-003 | [Green Architecture](CM-003-Green-Architecture.md) | 261–265 |
| CM-004 | [Hazard Punishment](CM-004-Hazard-Punishment.md) | 266–270 |
| CM-005 | [Environmental Conditions](CM-005-Environmental-Conditions.md) | 271–275 |
| CM-006 | [Course Trait Ratings](CM-006-Course-Trait-Ratings.md) | 276–280 |
| CM-007 | [Course Correlation](CM-007-Course-Correlation.md) | 281–285 |
| CM-008 | [Course Similarity](CM-008-Course-Similarity.md) | 286–290 |
| CM-009 | [Course Classification](CM-009-Course-Classification.md) | 291–295 |
| CM-010 | [Player Course Compatibility](CM-010-Player-Course-Compatibility.md) | 296–300 |

## Data flow
Raw acquisition → reference identity reconciliation → versioned course/hole geometry → physical measurements → shot/hole/round/event aggregation → baseline estimation → trait ratings → correlations and similarity → player fit → GraphQL publication.

## Source inventory
Candidate PGA TOUR queries: shotDetailsV4Compressed, CourseStats, CourseStatsOverview, ScorecardCompressedV3, LeaderboardCompressedV3, LeaderboardHoleByHole, TournamentOverview, TournamentPastResults, StatDetails, Tournaments. Verify response schemas and coverage before use. Additional authorized geometry, elevation, turf and weather sources are required; shot coordinates alone cannot establish terrain boundaries.

## Storage
PostgreSQL/PostGIS is proposed as authoritative storage; Python executes models; GraphQL serves materialized results. Optional Neo4j supports relationship exploration.
Schemas: reference, acquisition, tracking, course_geometry, course_environment, course_measurements, course_models, course_similarity, baselines, registry, validation.

Grain: course architecture version → hole version → feature; event setup → round setup → shot. Store source, units, CRS, effective date, sample size, coverage, baseline version, model version, run ID and uncertainty for each applicable output. Never overwrite permanent geometry with temporary setup.

## Formula and baseline policy
Each application has a unique F251–F300 identifier. Freeze reference cohorts, scaling parameters and fitted coefficients before evaluation. Demand ratings are 0–100 with higher meaning more demanding; difficulty is separate from quality. Similarity is symmetric and retains all pairs. Missing inputs are null, not zero; report coverage and suppress unsupported composites. All proposed weights require calibration.

## Validation gates
1. Reconcile course and hole identities.
2. Validate polygons, projected CRS, units and shot alignment.
3. Compare physical measurements with independent reference data.
4. Check rating bounds, similarity symmetry and complete self-similarity.
5. Prevent temporal leakage; use grouped and chronological held-out events.
6. Compare predictive models against player-only baselines; test calibration and interval coverage.
7. Record reproducible runs and publish only after passing documented thresholds.

## Implementation sequence
Pilot Waialae/Sony Open; acquire verified geometry and reconcile archived shots. Implement CM-001–005 measurements, then CM-006 ratings, CM-007–009 statistical models, and CM-010 projections. Add database migrations, Python modules, unit tests, backtests and GraphQL resolvers. Expand to Augusta, Sawgrass, Pebble Beach, Oakmont, Pinehurst No. 2, Torrey Pines South and Harbour Town after validation.

## Status and limitations
This catalog contains 10 design specifications and 50 applications, not executable production models. Applications 296–300 are proposed additions completing the supplied partial outline. No live acquisition, calibration or backtest is claimed. Do not publish illustrative numbers as measured course results.

## Maintenance
Version formulas, geometry, baseline cohorts, data adapters and outputs. Recompute only affected fingerprints and pairs after changes. Preserve prior results and record migration history.
