# Worked example — fully synthetic
Hypothetical early-career player, cutoff 2018-01-01. Five previous 4-round events (20 rounds). Each event total SG=0, no top25. The last 3 events are inside trailing 90 days, so recent history=12 rounds and 3 events, baseline=20 rounds. Past baseline SG=(4×0 repeated 5)/20=0; recent SG=0; SG gain=0; baseline and recent top25=0. All components zero. If a comparable peer cohort has 6 players including this player and their best component peer rank is 5th ascending, peer skill percentile 5/6=83.33%; results rank 2/6=33.33%; hidden gap=50 percentile points. This gap example is separate from the identical-player fixture.

Future 30 days: two 4-round events with +1 SG/round each and top-10 finishes. Future SG mean=(4×1+4×1)/8=1.0; delta=+1≥0.75, skill breakout label 1. Top25 future rate=2/2=1, baseline=0, delta=+1≥0.20, results label 1. The 90-day target is null if only these two future events occurred (minimum 3 and 12 rounds). This is illustrative label generation, not observed forecasts.

## Hypothetical logistic calculation, not fitted coefficients
Suppose three standardized covariates z=(1.2, 0.6, -0.2) and illustrative intercept -1.4, coefficients (0.8, 0.4, -0.5).
Logit = -1.4+0.8×1.2+0.4×0.6-0.5×(-0.2)=-0.10.
Probability = 1/(1+exp(0.10))≈0.475. Real coefficients come from time-forward historical training and are not these numbers. Model does not guarantee a breakout.

## Physical growth signal example (proposed)
Matched drive ball speed recent 181 mph vs earlier 176 mph = +5 mph; peer change median 1 mph, MAD 2 mph; robust z=(5-1)/(1.4826×2)=1.35. This candidate is meaningful only with valid comparable shots and maintained or improved dispersion. Not included in executable archive model.

## Behavioral growth example (proposed)
A player's bounce-back opportunities: 40, success 12 (30%). Pre-shot matched baseline expected 9 successes (22.5%); residual +7.5 percentage points. This is observed conditional scoring behavior, not demonstrated mental resilience. Need verified hole order and frozen expectation baseline to calculate actual result.

## Reproduce
Run the tests under tests/test_model.py (synthetic two-player fixture) for the exact first example, leakage check and edge cases. The real historical evaluation aggregate report is examples/historical_evaluation.json.
