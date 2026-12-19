# Methodology and formula register

## Definition
For an officially completed 18-hole stroke-play round, index holes by actual play order i=1..18 (not physical hole number). Define delta_i = strokes_i - par_i, including penalties. For i=1..17:

- Opportunity O_i = 1 if delta_i > 0; otherwise 0.
- Success B_i = 1 if delta_i > 0 and delta_(i+1) < 0; otherwise 0.

GolfDB+ BBR-001:
$$BBR_p=100\frac{\sum B_i}{\sum O_i}$$

The sums span eligible complete player rounds in the chosen tour and season through the cutoff date. B and O are integer counts; BBR is in percent, bounded [0,100]. Pool counts; do not average per-round percentages. Final hole is excluded as a trigger. Never bridge rounds, tournaments, or missing scorecards. A par after a bogey is not a successful bounce-back under this definition. Any over-par score is eligible, and any under-par next score succeeds, including eagle or better. No extra reward for severity.

Raw rate is null if completed rounds <20 or opportunities=0. Retain counts, including excluded rounds present in input, even when raw rate is null. Keep full precision in calculations; round only for display.

## Rating BBR-002 (custom)
Within the same tour, season, cutoff and data-source snapshot, include players with at least 20 complete rounds and 20 opportunities. Let N be that cohort size; L be the number of eligible players with strictly lower exact BBR; E be the number with exactly equal BBR (including self).

$$Rating_p=100\frac{L+(E-1)/2}{N-1}$$

Return null if player is not eligible or N<2. Exact rational ratios are compared before display rounding. Unique lowest/highest rate receives 0/100 respectively. Tied ranks use their averaged position, an all-tied cohort gets 50. Relative rating is not a probability or interval-scale measure. All players' ratings can move as cohort composition changes. Persist cohort snapshot and version.

## Scope and alternatives
Standard event stroke play only; source must exclude playoffs and nonstandard team rounds. Include completed rounds from missed-cut players; exclude incomplete/unofficial rounds. A round is identified by tour, season, event, player and official round number. Assumes one course's 18 distinct numbered holes played cyclically, either 1 or 10 or another verified starting hole. Date means official completion date in event local calendar. Source snapshot must be archived to reproduce historical revisions; cutoff alone does not enforce point-in-time knowledge.

Raw BBR is interpretable and comparable with the broad published TOUR definition but can be influenced by next-hole difficulty, birdie ability, course mix and sample sizes. It does not isolate mental resilience. Alternative definitions: par-or-better recovery (less selective), excess next-hole birdie probability relative to an appropriate baseline (harder to estimate), or shrinkage of proportions (better small-sample stability, but changes interpretation). Keep these as separately versioned metrics; do not label them BBR-001. The chosen extra 20-opportunity rating gate is a provisional reliability safeguard, not an empirically calibrated cutoff.

## Operational plan
Snapshot after a completed round, persist counts, rate, rating, eligible cohort size, source revision, cutoff, metric version and run ID. Review coverage and anomalies; stop on duplicate or invalid scores; never silently treat missing as par. Require revision-level reconciliation with official hole records before using in public player ratings. Process hole rows in O(H) time with O(H) storage, then sort unique player rates O(P log P); use partitioned aggregation/window functions for larger warehouse datasets.
