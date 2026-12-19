# Worked example (synthetic)

Consider one 18-hole round, shown by actual playing position. Positions 1 and 4 are over par; position 18 is also over par but is the last hole. Assume all holes par 4 in the invented fixture.

| Position | Strokes | To par | Opportunity | Success |
|---:|---:|---:|---:|---:|
| 1 | 5 | +1 | 1 | 1 (next position birdie) |
| 2 | 3 | -1 | 0 | 0 |
| 3 | 4 | 0 | 0 | 0 |
| 4 | 6 | +2 | 1 | 0 (next position par) |
| 5 | 4 | 0 | 0 | 0 |
| 6–17 | 4 each | 0 each | 0 | 0 |
| 18 | 5 | +1 | 0 (no next hole) | 0 |

1. Calculate strokes minus par.
2. Count 2 valid opportunities.
3. Count 1 successful transition.
4. Round diagnostic = 100 × 1/2 = 50%. A single round cannot qualify for season metric.
5. Repeat this invented pattern across 20 complete rounds: 20 successes / 40 opportunities = 50%. Include rounds with zero opportunities in completed round count.
6. Rank the eligible illustrative cohort using exact ratios.

| Player | Rounds | Opportunities | Successes | Raw BBR | Rating |
|---|---:|---:|---:|---:|---:|
| A | 20 | 40 | 40 | 100% | 100 |
| B | 20 | 40 | 20 | 50% | 50 |
| C | 20 | 40 | 20 | 50% | 50 |
| D | 20 | 40 | 0 | 0% | 0 |
| E | 19 | 38 | 38 | null | null |

For B, N=4, L=1, E=2: 100 × (1+0.5)/3=50. E is excluded even though its observed count ratio is 100%.

Example source spot-check: the public Gotterup Open Championship R4 scorecard shows a bogey on hole 11 and birdie on 12, consistent with one successful transition if consecutive. This is not a calculated seasonal player result.

Reproduce the complete example using the README commands. See expected_output.json; it is derived from the hand-checked table and verified against a SQLite LEAD calculation for the fixture counts.
