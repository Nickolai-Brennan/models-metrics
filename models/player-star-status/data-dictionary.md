# Data dictionary
| Field | Type / unit | Rule |
|---|---|---|
| player_id | text | PGA TOUR master ID; map platform accounts separately |
| as_of | date | Scoring cutoff |
| event_id | nullable text | Required for live event observations |
| metric | text | Metric name and source method |
| value | nullable number | Raw observation; nonnegative where applicable |
| unit | text | Accounts, rate, count or mentions/hour |
| window_start, window_end | date | Observation interval |
| observed_at | UTC timestamp | Collection time |
| source_url | text | Evidence link |
| cohort_version | text | Frozen comparison population |
| verification | text | Verified, estimated or missing |
| percentile | nullable float, 0–100 | Midrank within matching cohort |
| coverage | float, 0–1 | Sum of eligible planned weights |
| score | nullable float, 0–100 | Weighted result |
| status | text | complete_provisional or partial_provisional |

Survey is recognized respondents divided by eligible respondents. Unique followers are deduplicated observed spectators. Gallery is mean count per measured hole. Share is player gallery divided by observed event spectators in matching windows. Broadcast is mentions per monitored hour. Engagement is interactions per impressions, or a separately labeled follower-based variant. Mentions exclude own posts and deduplicate syndication. Active counts verified current sponsors, categories counts distinct sponsor categories, campaigns counts verified appearances in 90 days.
