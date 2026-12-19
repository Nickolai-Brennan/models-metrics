# Methodology
## Scope
Entity is a player at an as-of date, compared with a frozen, explicitly defined player cohort. Social windows are 30 days, campaign windows 90 days, and live measures are event-specific. An aggregate across events requires a separately documented weighting scheme. Scores are relative to the cohort.

## Normalization
For value x in a comparable cohort of N players, P = 100 × (count below x + 0.5 × count equal to x) / N. Include the target once. Require N ≥ 30 for this proposed implementation. Separate source methods, platforms, time windows and engagement denominator variants. Average available platform percentiles equally for followers and engagement, recording platform coverage. Do not sum accounts as unique fans. The reference scorer accepts already normalized percentiles and does not establish cohort identity or source validity.

## Components
Each component is the weighted mean of available percentiles, requiring ≥ 60% of planned metric weight. Missing values are unknown. The caller must suppress dependent gallery measures when they derive from the same counts.
| Component | Metric weights |
|---|---|
| Recognition | survey 0.60, unique_followers 0.40 |
| Social | followers 0.40, engagement 0.35, mentions 0.25 |
| Live | gallery 0.50, share 0.30, broadcast 0.20 |
| Endorsements | active 0.50, categories 0.30, campaigns 0.20 |

Full score = 0.30 × recognition + 0.30 × social + 0.25 × live + 0.15 × endorsements.
If components are missing, the implementation returns a provisional weighted mean of qualifying components only when their planned weights sum to at least 0.70. Report coverage and components with every score. A complete score remains provisional pending validation.

## Tiers
Use unrounded scores. Global star ≥90, Major star ≥75, Recognized player ≥60, Emerging visibility ≥40, otherwise Limited measured visibility. Thresholds and weights are proposed business choices. Compare alternative weights and validate labels against independent recognition data before public use.
