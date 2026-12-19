# Data dictionary and readiness
Grain: input player-event; output proxy player × monthly cutoff × horizon. Historical input is the authorized GolfDB+ ASA event CSV; raw columns are not verified PGA TOUR identifiers. Preserve separate source namespaces and map to PGA TOUR master ID before production.

| Input | Type / unit | Source / constraint |
|---|---|---|
| player id | source int/string | Stable within archive where possible; duplicate conflicts quarantined; not PGA TOUR ID |
| tournament id | source event ID | Observed event ID, map to PGA event ID |
| player | string | Display name, discarded before renaming player id to avoid column collision |
| date | ISO date | Event completion proxy, actual availability timestamps unavailable |
| season | integer | Archive season number; not debut/rookie year |
| course | string | Recorded venue label; distinct strings only, not verified course identity |
| n_rounds | integer | Keep 2–4; actual measured category rounds not independently confirmed |
| Finish | string | Tied/numeric, CUT/MDF; exclude unknown, WD/DQ; do not impute |
| sg_total | float strokes/round assumed | Field-relative event SG, no verified field-strength bridge |
| sg_ott / sg_app / sg_arg / sg_putt | float strokes/round assumed | All finite, additive to total within 0.05 strokes; missing excluded |

Cleaning counts are overlapping diagnostics; consolidated retained count recorded. Exact duplicate player-event groups quarantined completely (42 rows, 21 keys). 561 nonmissing additive mismatches above 0.05; 317 1-round entries; 7995 unknown/unrecognized finishes after quarantine. Do not choose a row by favorable performance. Rows rejected from scored model dataset may still indicate first observed season; use valid pre-clean identity/date records for that proxy. Archive absence is not absence of professional history.

## Derived features and outcomes
See formulas in methodology and model.py BASIC/EXTRA. SG changes in strokes/round, T25 rate/gap and rank features in fraction units (multiply by 100 for percentage points); counts in events/rounds/courses, observed_seasons numeric from archive; volatility in strokes/round. Labels 0/1/null. Predictor cutoff strictly historical; future windows only labels/censorship. Snapshot peer ranks use all eligible contemporaneous proxy rows, not future outcomes. Source revision and input digest retained in evaluation JSON. No rank history, scorecard sequence, physiology or physical metrics in current file.

## Production contracts (missing)
- Reference player: PGA TOUR master ID, crosswalk source namespace/player ID, date of birth if publicly verified, official pro debut season and date, tour rookie season and qualification route with effective timestamps and source. Never infer official status from observed archive.
- Event/round: tour/event/course/round IDs, date/time completion, field strength, official score, comparable strokes gained, category round coverage and source published-at/revision timestamp.
- Shot: player/event/round/hole/order, start/end coordinates/lie, par, official scored stroke, carry/total, launch/spin/apex/club and ball speed, units, wind/elevation, intended target only if available, reference baseline version and timestamps.
- Behavioral features: prior/next outcome in actual play order, pre-shot leaderboard/cut context, condition difficulty, expected probability, opportunity/coverage counts. Existing bounce-back metric ID players.bounce_back_rate; see repository metric package. Do not infer psychological traits.
- Development/qualification: WAGR/NCAA/PGA TOUR University dated points, KFT/DP World/Q-School eligibility, tour status and transitions; field-strength bridge with overlap and version.
- Ranking: dated OWGR point averages/ranks/population with coverage and original published dates; define separate unranked state.
- Prediction output: player/date/horizon, cohort, model and data versions, component outputs/coverage, conditional probabilities, uncertainty, eligibility flag, explanations and reason unavailable.

Prospect and qualifier models require separate matched training data; never mix amateur and PGA Tour raw SG without normalization and clear provenance.
