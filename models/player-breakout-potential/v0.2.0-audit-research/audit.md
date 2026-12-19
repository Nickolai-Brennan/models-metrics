# Three independent audits and improvement loop
## Statistical audit
- Baseline subtraction creates mathematical coupling: for stable true skill, past = skill + error and future = skill + independent error, Cov(past, future - past) = -Var(past error). A low measured baseline predicts apparent improvement without any actual skill change.
- Synthetic stationary-skill experiment (seed 19, 50,000 observations, independent Normal(0,0.7) errors): 22.44% apparent breakouts at +0.75, AUC 0.847 for ranking by negative baseline, correlation -0.706. This is not an estimate of the fraction of real v0.1 results caused by coupling.
- Original holdout is spent. Overlapping monthly labels and repeated players reduce effective independence; original candidate selection and self-comparison cannot establish superiority. Use fixed chronological splits, purge label windows, compare against constant and level-only models, cluster uncertainty and test nonoverlapping windows.
- Separate score and finish assessability from breakout conditional on observations. Missing follow-up is not failure. Finish gain has a ceiling when baseline >80%.
## Mathematical audit
- A difference of two means is not acceleration. Estimate time slope and curvature in explicit units using event-date WLS, capped date weights, distinct-date and effective-sample thresholds. Disjoint-window shrinkage handles noisy change.
- Maximum of four independent uniform percentiles exceeds .80 with probability 1-.8^4=.5904; illustrative multiple-comparison effect, not an observed frequency. Avoid opportunistic maximum; named component gaps, ties and minimum cohort, persistent across two windows.
- Growth labels require forward measured improvement over an older anchored reference and persistence in both future chronological halves. Still not an independently measured latent-skill outcome; residual coupling remains.
## Data-science audit
- Quarantine ambiguous player-event keys (21 keys, 42 rows); keep independent measurement masks. From 36,864 source rows, 36,822 starts, 28,883 valid total SG, 28,329 reconciled components, 28,827 valid finishes. 552 finish-valid records lack reconciled components; 56 valid SG rows lack valid finish. No finish-valid rows lack total SG.
- Archived first observation is not debut, archive event date not actual availability timestamp, no trustworthy cross-tour adjustment, no verified cohort stage. The data support only proxy research.
- Named skill coverage 744/1764 snapshots (42.2%); do not assign missing rank zero. No fabricated physical or mental measures.
## Resolution
1. Wrote three independent modules; 23 module tests passed.
2. Integrated stricter labels and candidate comparison; nine integration tests passed (32 total).
3. Replayed fixed historical experiment; retain simpler model as comparator; do not promote more complex candidates without fresh evidence.
4. Freeze this research revision. Acquire common-reference round and prospect data, verify as-of timestamps, freeze target and candidate selection, obtain a genuinely new forward test; iterate only on development data. New test once, not until desired result.
