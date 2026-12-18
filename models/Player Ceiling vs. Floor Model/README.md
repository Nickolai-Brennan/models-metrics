# GolfDB+ | Player Ceiling vs. Floor Model

**Model name:** Player Performance Ceiling & Floor (PCF)  
**Model ID:** GDB_MODEL_PCF_001  
**Status:** Proposed specification; not backtested or deployed.

## Original chat request

> Create metric to analyze a players high ceiling verse floor

> Original custom instructions no longer available

## Objective

Measure how good a golfer can be near maximum potential, how poorly they perform when struggling, and how consistently they perform between extremes.

- Ceiling: How dominant a player can be.
- Floor: How well a player performs on bad days.
- Consistency: How reliably a player performs near expected level.
- Upside: How much better a player can perform relative to typical performance.
- Downside: How far performance can deteriorate.

Integrate with GolfDB+ Player Ratings, Caddy Zone, Player Trajectory, Course Compatibility and Event Projection models.

## 1. Player performance profiles

| Profile | Ceiling | Floor | Interpretation |
|---|---:|---:|---|
| High ceiling / High floor | 98 | 85 | Elite, reliable performer |
| High ceiling / Low floor | 96 | 42 | Explosive but unpredictable |
| Low ceiling / High floor | 74 | 65 | Steady, limited upside |
| Low ceiling / Low floor | 58 | 28 | Limited competitive potential |

Illustrative ratings, not calculated player results.

## 2. Core statistical measurements

Use field-adjusted strokes gained per round as the primary measurement. Raw scoring averages can be misleading because course difficulty, weather and field strength change between events.

| Metric | Definition |
|---|---|
| P95 | Exceptional performance |
| P90 | Sustainable high-end ceiling |
| P75 | Above-average performance |
| P50 | Typical performance |
| P25 | Below-average performance |
| P10 | Sustainable low-end floor |
| P05 | Extreme downside |
| Mean | Average performance |
| Standard deviation | Performance volatility |

P90 and P10 establish the central 80% performance range and are less sensitive to individual outliers than career-best and career-worst rounds.

## 3. GolfDB+ metric formulas

### 3.1 Adjusted Round Performance (ARP)

$$ARP_r=SG_{field,r}+FSA_r$$

SG is strokes gained relative to the comparable field for that round; FSA is the field strength adjustment relative to a common PGA TOUR reference population. Positive values indicate better performance. Do not apply FSA again if SG is already adjusted to that population.

### 3.2 Player Ceiling (PC)

$$PC=P_{90}(ARP)$$

Performance level met or exceeded approximately 10% of the time.

### 3.3 Player Floor (PF)

$$PF=P_{10}(ARP)$$

Performance level met or exceeded approximately 90% of the time.

### 3.4 Performance Range (PR)

$$PR=PC-PF$$

Larger range indicates greater variability. Smaller range indicates consistency, not necessarily better performance.

### 3.5 Player Upside (PU)

$$PU=PC-P_{50}(ARP)$$

Additional performance above a typical round.

### 3.6 Player Downside (PD)

$$PD=P_{50}(ARP)-PF$$

Performance typically at risk on a poor day.

### 3.7 Upside-to-Downside Ratio (UDR)

$$UDR=PU/PD$$

| Ratio | Classification |
|---|---|
| 2.00+ | Exceptional upside relative to downside |
| 1.50–1.99 | Strong upside |
| 1.10–1.49 | Favorable upside |
| 0.90–1.09 | Balanced |
| 0.50–0.89 | Downside dominant |
| Below 0.50 | Significant downside |

Return null when downside is zero or statistically indistinguishable from zero.

## 4. Ceiling and floor calculator

The original chat included interactive sliders for P90, P50 and P10. Static equivalent:

| Input/output | Example |
|---|---:|
| Ceiling P90 | +4.5 SG |
| Typical P50 | +1.0 SG |
| Floor P10 | -2.5 SG |
| Upside | 3.5 |
| Downside magnitude | 3.5 |
| Performance range | 7.0 |
| Upside/downside ratio | 1.00 |
| Classification | Balanced |

Original slider ranges: ceiling -1 to 9; median -4 to 5; floor -8 to 3; step 0.1. Enforce floor <= median <= ceiling. Reset to example values.

## 5. Convert measurements into 0–100 player ratings

| Rating | Calculation |
|---|---|
| Ceiling Rating | 100 × percentile rank of PC |
| Floor Rating | 100 × percentile rank of PF |
| Consistency Rating | 100 × (1 − percentile rank of PR) |
| Upside Rating | 100 × percentile rank of PU |
| Downside Protection | 100 × (1 − percentile rank of PD) |
| Typical Performance Rating | 100 × percentile rank of P50 |

Use a consistent eligible reference population and versioned baseline.

### Ceiling and Floor Composite Rating (CFCR)

$$CFCR=0.40C+0.35F+0.15M+0.10K$$

| Component | Weight |
|---|---:|
| Ceiling rating (C) | 40% |
| Floor rating (F) | 35% |
| Typical performance rating (M) | 15% |
| Consistency rating (K) | 10% |

Rewards elite performance and avoidance of poor rounds. Initial proposed weights, not historically optimized coefficients.

## 6. Player comparison matrix

Plot floor rating on the horizontal axis and ceiling rating on the vertical axis; use the 50th percentile as the quadrant boundary.

| Player | Ceiling | Floor | Spread | Classification |
|---|---:|---:|---:|---|
| A | 98 | 90 | 8 | Elite |
| B | 95 | 36 | 59 | Explosive |
| C | 48 | 80 | -32 | Steady |
| D | 30 | 24 | 6 | Struggling |
| E | 84 | 66 | 18 | Strong all-around |
| F | 69 | 45 | 24 | Inconsistent |

Hypothetical players. Spread is the difference between independently normalized ratings, not actual SG performance range. Negative rating spread is possible.

## 7. Individual skill ceiling and floor

| Skill | Floor | Typical | Ceiling |
|---|---:|---:|---:|
| Off the tee | 52 | 81 | 98 |
| Approach | 48 | 76 | 96 |
| Around the green | 41 | 65 | 85 |
| Putting | 18 | 60 | 92 |
| Scrambling | 35 | 70 | 88 |
| Scoring | 55 | 80 | 97 |
| Caddy Zone | 47 | 75 | 94 |

Illustrative normalized measurements, not observed player statistics. A golfer may have an elite ball-striking ceiling but extremely low putting floor; winning potential may depend heavily on putting. Calculate total performance percentiles from total round performance directly; adding individual skill percentiles ignores correlations.

## 8. Measurement periods

| Period | Purpose |
|---|---|
| Last 12 rounds | Immediate form indicator |
| Last 24 rounds | Short-term performance |
| Last 50 rounds | Current competitive ability |
| Last 100 rounds | Established performance |
| Rolling 365 days | Primary player rating |
| Season | Annual comparison |
| Rolling 3 years | Long-term development |
| Career | Historical ability |
| Course specific | Course compatibility |
| Event specific | Tournament compatibility |

Calculate conditional measurements for majors, strong fields, grass types, weather, pressure and course difficulty.

### Minimum sample requirements

| Rounds | Model status |
|---:|---|
| 0–11 | Insufficient data |
| 12–29 | Preliminary |
| 30–59 | Developing |
| 60–99 | Established sample |
| 100+ | Preferred sample |

Provisional thresholds. Measure reliability using event-clustered bootstrap intervals and out-of-sample testing.

## 9. Event projection integration

Round-level ceilings and floors feed tournament-level simulations.

| Example four-round outcome | Score |
|---|---:|
| Ceiling | -19 |
| Median | -10 |
| Floor | -1 |

| Outcome | Illustrative probability |
|---|---:|
| Win | 8% |
| Top 5 | 21% |
| Top 10 | 35% |
| Top 25 | 62% |
| Make cut | 87% |

Not a fitted simulation. Four-round scores are conditional on completing four rounds. Account for course difficulty, field strength, weather, player-course compatibility, round-to-round correlation and cut rules. Do not multiply single-round ceiling by four; tournament ceiling is derived from the entire tournament distribution.

## 10. Database structure

Proposed schema: models.

| Table | Purpose |
|---|---|
| player_performance_distribution | Raw performance percentiles |
| player_ceiling_floor | Overall ceiling and floor measurements |
| player_ceiling_floor_skill | Skill-specific distributions |
| player_ceiling_floor_context | Conditional performance measurements |
| player_ceiling_floor_history | Historical rating snapshots |
| player_event_projection | Tournament outcome distributions |
| ceiling_floor_baselines | Versioned reference populations |
| ceiling_floor_validation | Backtest and calibration results |

### Primary table: models.player_ceiling_floor

| Column | Type |
|---|---|
| player_id | UUID |
| season | INTEGER |
| as_of_date | DATE |
| measurement_period | VARCHAR |
| rounds_played | INTEGER |
| mean_performance | DECIMAL |
| p05_performance | DECIMAL |
| p10_performance | DECIMAL |
| p25_performance | DECIMAL |
| p50_performance | DECIMAL |
| p75_performance | DECIMAL |
| p90_performance | DECIMAL |
| p95_performance | DECIMAL |
| standard_deviation | DECIMAL |
| performance_range | DECIMAL |
| upside | DECIMAL |
| downside | DECIMAL |
| upside_downside_ratio | DECIMAL |
| ceiling_rating | DECIMAL |
| floor_rating | DECIMAL |
| consistency_rating | DECIMAL |
| composite_rating | DECIMAL |
| player_classification | VARCHAR |
| baseline_version | VARCHAR |
| model_version | VARCHAR |
| sample_status | VARCHAR |
| calculated_at | TIMESTAMPTZ |

## 11. GolfDB+ data flow integration

```mermaid
graph TD
    A[PGA TOUR API / TOURCAST] --> B[Shot Tracking]
    B --> C[Hole Tracking]
    C --> D[Round Tracking]
    D --> E[Adjusted Round Performance]
    E --> F[Performance Distribution Engine]
    F --> G[Ceiling and Floor Model]
    G --> H[Player Ratings]
    G --> I[Caddy Zone Projections]
    G --> J[Event Projections]
    G --> K[Player Trajectory]
    G --> L[Course Compatibility]
    G --> M[Historical Model Snapshots]
```

## 12. Model validation

Backtest using historical GolfDB+ data and verified 2026 round-level measurements.

| Validation test | Target |
|---|---|
| Ceiling exceedance | Approximately 10% |
| Floor breach | Approximately 10% |
| Results inside predicted range | Approximately 80% |
| Percentile ordering | 100% valid |
| Tournament probability calibration | Predicted vs observed rates |
| Data leakage | Zero |
| Player identity reconciliation | 100% for included records |
| Historical reproducibility | Identical inputs produce identical outputs |

Use only information available before each predicted round or event.

## Implementation Notes

- **Assumptions:** P90 and P10 represent sustainable performance extremes. Primary model uses a rolling 365-day window and field-adjusted round performance.
- **Risks:** Small samples, injuries, changing ability, incomplete SG coverage, missed cuts and inconsistent field adjustments distort distributions.
- **Next Steps:** Register formulas in the GolfDB+ statistical dictionary, implement Python calculation engine, expose results through GraphQL, and backtest against verified historical rounds.
- **Alternatives:** Quantile regression, exponentially weighted percentiles, Bayesian hierarchical models and conditional tournament simulations may improve predictive performance.
- **Performance Considerations:** Precompute player distributions after completed rounds; store historical snapshots instead of recalculating on every frontend request.
- **Maintenance Considerations:** Version formulas, reference populations, sample thresholds and composite weights. Recalculate after each completed round and periodically audit calibration.

**Current status:** Proposed model specification. Weights, classification thresholds and sample requirements are initial design decisions. No historical backtest, database migration or model deployment has been performed.

**Archival note:** This README preserves the substantive model discussion and all twelve sections. Interactive chat graphics are represented by static tables, descriptions and Mermaid rather than executable chat widgets.
