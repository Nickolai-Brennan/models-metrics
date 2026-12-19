# Data dictionary and data acquisition
Ledger: player (archive ID), event (archive event ID), date (archive event date proxy), season, rounds, sg_total and component sg_ott/app/arg/putt (per-round), top25 (recognized finish indicator), start_valid, sg_valid, components_valid, finish_valid. Exact source column mapping and validation in ledger.py. Quarantine all ambiguous duplicate keys; do not infer starts from SG or infer finish from components.
Snapshot: date, observed_seasons (proxy), start_rounds, recent_starts, hist_starts, recency_days, sg_ok/finish_ok, sg_recent/anchor/current, sg_recent_rounds/anchor_rounds, finish_recent/anchor/current, finish_recent_n/anchor_n, finish_ceiling_limited, sg_slope/curvature/slope_se/effective_n/window_velocity/recent_volatility, hidden_ott/app/arg/putt and persistent_* (nullable).
Labels per horizon: sg_assessed/finish_assessed, sg_forward/finish_forward, sg_legacy (comparison on same rows, not v0.1 exact model), sg_equal_event. Binary or null. Aggregate JSON only excludes row-level predictions and IDs.
## Required next data
- GolfDB+ verified PGA TOUR master ID, amateur/qualifier/rookie status and transition date, tour and actual debut season; no first-seen substitution in production.
- Round-level common-reference SG and adjustment versions, event fields/strength and complete starts, withdrawals, missed cuts and publication timestamps.
- Historical ranking snapshots and point-in-time trajectory, qualifying milestones, tour progression.
- Shot tracking (clubhead and ball speed, dispersion by distance/lie, carry, proximity, mishit/penalty rate), range-to-competition transfer, equipment changes; measurement coverage and uncertainty.
- Behavioral proxies (post-error recovery, pressure-context residuals, decision quality adjusted for course/difficulty); do not claim mental state or diagnose players. Include only validated incremental signals; self-reports require consent.
All prospective records need source/version, event timestamp and availability timestamp; external data access/licensing must be verified.
