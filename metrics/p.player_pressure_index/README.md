# GolfDB+ | Player Pressure Index (PPI)

`players.player_pressure_index`

## Original request
> Create players.player_pressure_index metric
>
> It tracks a players final 2 days of play and identifies if the player plays well under pressure or if player tends to slip and fall back

The **Player Pressure Index (PPI)** is a proprietary GolfDB+ metric designed to measure a player's ability to maintain or improve their performance during the final two rounds of a tournament, particularly when competing for a win, top-five or top-ten finish.

The model should distinguish between players who perform well on weekends generally and players who elevate their performance when genuinely in contention.

## 1. Rating scale
I recommend a **0–100 scale**, with 50 representing neutral pressure performance.

| PPI | Classification |
|---:|---|
| 90–100 | Exceptional pressure performer |
| 80–89.99 | Elite pressure performer |
| 70–79.99 | Strong under pressure |
| 60–69.99 | Above-average performer |
| 40–59.99 | Neutral / stable performer |
| 30–39.99 | Below-average performer |
| 20–29.99 | Pressure vulnerable |
| 10–19.99 | Frequent late-event decline |
| 0–9.99 | Severe late-event decline |

## 2. Model components
| Component | Weight |
|---|---:|
| Sunday performance | 30% |
| Contention performance | 25% |
| Leaderboard position retention | 20% |
| Saturday performance | 15% |
| Late-round execution | 10% |

The final round receives twice the weight of the third round because it directly determines the tournament outcome.

## 3. Measuring the level of pressure
Not every weekend round should be treated equally. A player shooting 65 from 60th place is different from a player shooting 65 while protecting a one-stroke lead.

Pressure is assigned using the leaderboard position **before the round begins**, preventing hindsight from influencing the measurement.

| Starting situation | Pressure level | Weight |
|---|---:|---:|
| Leading or tied for lead | 10 | 2.50x |
| 1–2 strokes behind | 9 | 2.25x |
| 3–4 strokes behind | 8 | 2.00x |
| 5–6 strokes behind | 7 | 1.75x |
| Remaining top 10 | 6 | 1.50x |
| 11th–20th | 4 | 1.00x |
| 21st–40th | 2 | 0.50x |
| 41st or worse | 1 | 0.25x |

Apply the first matching condition. These are initial model weights that will require historical calibration.

## 4. Primary formula
Each of the five model components is normalized to a 0–100 scale.

```text
PPI = 0.15*R3 + 0.30*R4 + 0.20*PR + 0.25*CP + 0.10*LE
```

| Variable | Metric |
|---|---|
| R3 | Third-round performance |
| R4 | Final-round performance |
| PR | Position retention |
| CP | Contention performance |
| LE | Late-round execution |

### 4.1 Saturday and Sunday performance
Measure performance relative to both the field and the player's expected ability.

`SG_residual = SG_actual - SG_expected`

For example, a player expected to gain 1.5 strokes against the field who gains 3.5 strokes under pressure produces a positive residual of 2.0.

Expected performance should be established before the tournament using historical player form, course difficulty and field strength.

This prevents elite players from automatically receiving high pressure ratings simply because they are better golfers.

### 4.2 Leaderboard position retention
`PR_raw = (Position_start - Position_end)/(N-1)`

Where N represents the number of eligible weekend competitors. Use midranks for tied positions.

| R3 starting position | Final position | Positions gained |
|---:|---:|---:|
| 12 | 3 | +9 |
| 5 | 2 | +3 |
| 1 | 1 | 0 |
| 3 | 14 | -11 |
| 2 | 28 | -26 |

Position retention must also account for starting position and strokes behind the leader. Maintaining first place should be rewarded even though the player gained zero positions.

The normalized component should measure actual position retention against the expected retention of comparable players in comparable starting situations.

### 4.3 Contention performance
Measure whether players outperform their expected scoring ability as pressure increases.

`CP_raw = sum(w_i * (SG_i - E[SG_i])) / sum(w_i)`

Only include rounds with pressure levels of 6 or higher in this component.

| Metric | Definition |
|---|---|
| Lead conversion rate | Wins after holding the 54-hole lead |
| Lead retention rate | Leads maintained from round start to finish |
| Top-five retention | Top-five finishes when starting Sunday inside the top five |
| Top-ten retention | Top-ten finishes when starting Sunday inside the top ten |
| Contention collapse rate | Frequency of significant declines from contention |
| Comeback conversion | Wins when starting Sunday behind the leader |
| Pressure SG differential | Adjusted SG under high pressure minus adjusted SG under low pressure |
| Pressure scoring variance | Scoring consistency during contention |

### 4.4 Late-round execution
Using the Shot Tracker hole-by-hole and shot-by-shot data, evaluate how the player performs as the tournament approaches completion.

| Sunday hole segment | Weight |
|---|---:|
| Holes 1–9 | 15% |
| Holes 10–12 | 15% |
| Holes 13–15 | 25% |
| Holes 16–18 | 45% |

Use actual playing order rather than physical hole number when players start on different tees.

Measure field-adjusted hole scoring, strokes gained, bogey avoidance, scrambling, putting conversion and Caddy Zone opportunity conversion.

Caddy Zone measurements should initially be diagnostic supporting metrics rather than additional scoring weights, avoiding double-counting shot quality.

## 5. Identifying player pressure tendencies
The model should generate a pressure profile in addition to the numerical rating.

Illustrative pressure curves: a pressure riser improves as pressure increases; a stable player remains near expected performance; a pressure decliner falls below expected performance.

| Player archetype | Description |
|---|---|
| Elite Closer | Converts leads into victories |
| Pressure Riser | Improves as pressure increases |
| Weekend Charger | Climbs the leaderboard during R3 and R4 |
| Lead Protector | Maintains strong starting positions |
| Consistent Performer | Minimal change across pressure levels |
| Saturday Specialist | Strong R3 but weaker R4 |
| Sunday Specialist | Elevates performance during R4 |
| Lead Vulnerable | Frequently loses tournament leads |
| Pressure Decliner | Performance deteriorates as pressure increases |
| Volatile Performer | High variance under pressure |

A player can have multiple archetypes.

## 6. PPI calculator example
The original interactive calculator allowed each normalized component to vary from 0 to 100, with a reset to 50.

| Component | Example |
|---|---:|
| Saturday | 79 |
| Sunday | 88 |
| Position retention | 84 |
| Contention | 85 |
| Late execution | 68 |

Calculated PPI: 83.10. The separate illustrative profile displayed 82.4; it was synthetic, not a computed rating.

## 7. Player Pressure Index data catalog
**Schema:** players

**Table:** player_pressure_index

**Grain:** One player per evaluation date, measurement window and model version.

| Column | Data type | Definition |
|---|---|---|
| player_id | VARCHAR | Master PGA TOUR player ID |
| evaluation_date | DATE | Rating calculation date |
| period_type | VARCHAR | Measurement window |
| model_version | VARCHAR | Formula version |
| pressure_index | DECIMAL | Overall 0–100 PPI |
| pressure_rank | INTEGER | Ranking among eligible players |
| pressure_percentile | DECIMAL | PPI percentile |
| pressure_classification | VARCHAR | Rating classification |
| pressure_archetype | VARCHAR | Primary player tendency |
| r3_pressure_score | DECIMAL | Saturday rating |
| r4_pressure_score | DECIMAL | Sunday rating |
| position_retention_score | DECIMAL | Leaderboard retention rating |
| contention_score | DECIMAL | Contention rating |
| late_execution_score | DECIMAL | Closing-hole rating |
| weekend_sg_avg | DECIMAL | Average weekend SG |
| pressure_sg_avg | DECIMAL | Average high-pressure SG |
| pressure_sg_residual | DECIMAL | SG above expected |
| pressure_sg_differential | DECIMAL | High vs. low-pressure difference |
| pressure_variance | DECIMAL | Performance variability |
| avg_positions_gained_r3 | DECIMAL | Saturday movement |
| avg_positions_gained_r4 | DECIMAL | Sunday movement |
| lead_conversion_rate | DECIMAL | 54-hole lead conversion |
| top5_retention_rate | DECIMAL | Top-five retention |
| top10_retention_rate | DECIMAL | Top-ten retention |
| collapse_rate | DECIMAL | Contention collapse frequency |
| weekend_events | INTEGER | Eligible events |
| pressure_rounds | INTEGER | High-pressure rounds |
| effective_sample_size | DECIMAL | Weighted sample size |
| confidence_score | DECIMAL | Rating reliability |
| ppi_floor | DECIMAL | Lower uncertainty bound |
| ppi_ceiling | DECIMAL | Upper uncertainty bound |
| created_at | TIMESTAMP | Record creation time |

## 8. Supporting database architecture
This model should integrate into the existing GolfDB+ tracking hierarchy, using round, hole and event data rather than creating a separate acquisition pipeline.

```mermaid
flowchart TD
    A[PGA TOUR API / TOURCAST] --> B[Shot Tracking]
    B --> C[Hole Tracking]
    C --> D[Round Tracking]
    D --> E[Event Tracking]
    F[Historical Results 2001-2025] --> E
    D --> G[Pressure Round Evaluation]
    E --> G
    C --> H[Late Hole Evaluation]
    G --> I[Pressure Model Engine]
    H --> I
    J[Player and Field Baselines] --> I
    I --> K[Player Pressure Index]
    K --> L[Player Profile]
    K --> M[Pressure Leaderboard]
    K --> N[Event Projection Model]
    K --> O[Player Ratings]
```

| Supporting table | Purpose |
|---|---|
| models.pressure_round_evaluation | Individual round pressure measurements |
| models.pressure_hole_evaluation | Hole-level pressure execution |
| models.pressure_event_evaluation | Tournament pressure results |
| baselines.pressure_scoring | Expected scoring by pressure situation |
| baselines.position_retention | Expected leaderboard movement |
| players.player_pressure_index | Final player ratings |
| models.pressure_model_versions | Formula and weight history |

## 9. Measurement periods
The index should be calculated across multiple time windows to identify whether a player's pressure performance is improving or declining.

- Last 5, 10 and 20 completed events
- Rolling 30, 90 and 180 days
- Rolling 365 days
- Current season and previous season
- Rolling three years
- Career
- Major championships
- Signature events
- Regular PGA TOUR events
- Events entered Sunday inside the top ten
- Events entered Sunday within three strokes of the lead

Illustrative trend (synthetic): 2022: 58; 2023: 64.5; 2024: 61.2; 2025: 75.6; 2026: 82.4. Change since 2022: +24.4.

## 10. GolfDB+ Pressure Leaderboard
The application should include a dedicated leaderboard within the Players section.

Demonstration using fictional player records:

| Rank | Player | PPI | R3 | R4 | PR |
|---:|---|---:|---:|---:|---:|
| 1 | Player A | 94.2 | 89 | 96 | 95 |
| 2 | Player B | 88.7 | 82 | 94 | 88 |
| 3 | Player C | 82.4 | 79 | 88 | 84 |
| 4 | Player D | 71.6 | 76 | 70 | 72 |
| 5 | Player E | 52.1 | 65 | 44 | 51 |
| 6 | Player F | 34.8 | 61 | 22 | 29 |
| 7 | Player G | 21.5 | 40 | 12 | 18 |

## 11. Statistical normalization and reliability
A player with two excellent Sunday performances should not automatically outrank someone with 100 strong Sunday performances.

Normalize each raw component using a frozen historical reference distribution. One proposed transformation is:

`ComponentScore = 100 * Phi(z)`

Where Phi is the standard normal cumulative distribution function and z is the standardized, direction-adjusted component result.

Then apply sample-size shrinkage:

`PPI_adjusted = 50 + n_eff/(n_eff+20)*(PPI_raw-50)`

The initial shrinkage constant of 20 should be calibrated through backtesting.

| High-pressure rounds | Initial reliability classification |
|---:|---|
| 0–4 | Insufficient data |
| 5–14 | Preliminary |
| 15–29 | Developing |
| 30–59 | Moderate |
| 60–99 | High |
| 100+ | Very high |

These are provisional coverage categories, not statistically validated confidence levels. Actual uncertainty bounds should be estimated using tournament-level resampling.

## 12. Integration with existing GolfDB+ models
The PPI becomes a supporting variable for several existing models.

| Model | Application |
|---|---|
| Player Rating | Composure and under-pressure ratings |
| Event Projection | Adjust expected weekend performance |
| Caddy Zone | Compare shot execution under pressure |
| Prospect Projection | Identify developing competitive composure |
| Player Trajectory | Track changes in pressure performance |
| Event Prestige | Evaluate performance in high-stakes events |
| Live Shot Tracker | Update pressure situations during play |
| Career Performance | Compare career-long pressure tendencies |

The most valuable predictive application will be adjusting a player's expected finishing distribution after the second and third rounds, provided the index demonstrates predictive value on unseen tournaments.

## 13. Historical backtesting plan
| Phase | Period | Purpose |
|---|---|---|
| Historical collection | 2001–2026 | Establish available coverage |
| Model development | 2001–2018 | Develop baseline distributions |
| Calibration | 2019–2022 | Optimize component weights |
| Validation | 2023–2025 | Test predictive reliability |
| Final holdout | 2026 | Evaluate untouched tournaments |

Use a simplified historical model when shot-level or strokes-gained data is unavailable. Keep simplified and full-model versions distinguishable rather than treating them as directly equivalent.

Evaluate whether high-PPI players subsequently retain leads, convert top-ten opportunities and outperform their expected weekend scoring more frequently than low-PPI players.

## Implementation Notes
```yaml
metric:
  id: players.player_pressure_index
  name: Player Pressure Index
  abbreviation: PPI
  version: 1.0.0
  status: proposed
  category: player_performance
  subcategory: competitive_pressure
  scale_min: 0
  scale_max: 100
  neutral_baseline: 50
  higher_is_better: true
  update_frequency: round_completion
  components:
    saturday_performance: 0.15
    sunday_performance: 0.30
    position_retention: 0.20
    contention_performance: 0.25
    late_round_execution: 0.10
  dependencies:
    - shot_tracking
    - hole_tracking
    - round_tracking
    - event_tracking
    - player_statistics
    - event_leaderboard
    - pressure_baselines
```

| Category | Implementation consideration |
|---|---|
| Assumptions | Standard four-round individual stroke-play events. |
| Risks | Small samples, survivor bias, overlapping components, historical coverage gaps and confusing general skill with pressure performance. |
| Next Steps | Audit historical round results, reconstruct 36-hole and 54-hole standings, establish baselines and calculate initial player ratings. |
| Alternatives | Create a round-results-only historical PPI and a full TOURCAST PPI. |
| Performance Considerations | Precompute round evaluations and incrementally refresh player ratings after round completion. |
| Maintenance Considerations | Version formulas, retain historical rating snapshots and periodically recalibrate weights. |

**Development status:** Proposed metric specification. The weights, classifications, pressure thresholds and archetypes are design decisions selected for V1. They have not been historically calibrated, and no actual player ratings or database changes have been executed.

**Archive note:** Adapted from the original ChatGPT discussion into GitHub Markdown. Interactive visualizations are represented by static descriptions and example data rather than executable chat widgets.
