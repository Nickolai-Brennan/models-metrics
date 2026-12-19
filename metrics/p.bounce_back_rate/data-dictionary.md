# Data contract (CSV adapter)

Source: GolfDB+ authoritative finalized PGA TOUR hole tracking/scorecard records; exact physical database mapping has not yet been verified. Adapter must select an approved, versioned snapshot; scope eligibility upstream.

| Field | Type | Required | Definition / constraint |
|---|---|---|---|
| tour | string | yes | Canonical tour code; PGA by default |
| season | integer | yes | Official tour season (not necessarily date year) |
| event_id | string | yes | Stable event ID, nonblank |
| player_id | string | yes | Stable PGA TOUR master ID for PGA; nonblank |
| round_number | positive int | yes | Official stroke-play round; excludes playoffs |
| round_date | ISO date | yes | Official local completion date; same within round |
| play_order | integer 1–18 | yes | Actual sequence from starting tee |
| hole_number | integer 1–18 | yes | Physical hole; cyclic numbering in play order |
| par | integer 3–6 | yes | Official par for this event/course/round/hole |
| strokes | positive int | yes | Final gross strokes including penalties |
| round_status | enum | yes | complete / incomplete; consistent in round |

Natural key: (tour, season, event_id, player_id, round_number, play_order). Duplicate rows are rejected, not silently collapsed. Full eligible round requires all 18 positions, all distinct numbered holes, cyclic physical order, complete status. Partial rows count toward excluded round count; entirely missing rounds cannot be detected from this table alone. Source manifest/round participation reconciliation is necessary to measure coverage. Do not infer start tee from physical hole number. Rows with missing required values or malformed relevant fields error rather than impute. External historical scorecards may need a verified order adapter.

Outputs: completed_rounds, excluded_rounds, opportunities, successes (integers); bounce_back_pct (float percent or null); bounce_back_rating (float 0–100 or null). Snapshot includes tour, season, as_of, metric_version and rating_cohort_size. Persist source revision separately. No rounding until display.
