# Worked example
Synthetic component percentiles are recognition 80, social 70, live 90 and endorsements 60. Each metric within a component uses the same percentile in the example fixture.

1. Recognition contribution = 0.30 × 80 = 24.
2. Social contribution = 0.30 × 70 = 21.
3. Live contribution = 0.25 × 90 = 22.5.
4. Endorsement contribution = 0.15 × 60 = 9.
5. Sum = 76.5 points, Major star, 100% component coverage.

With only recognition, social and live qualifying, coverage is 0.85 and the provisional score is 67.5 / 0.85 = 79.4118. Below 0.70 coverage, no score is returned.

Run `python3 implementation/star_status.py examples/synthetic.json` from the package folder.
