# Source register (accessed 2026-12-19)

1. PGA TOUR, [Scoring statistics category](https://beta.pgatour.com/stats/scoring). Official PGA TOUR primary source: lists Bounce Back and the observed leader statistic. Page is a changing snapshot; the main individual stat endpoint could not be opened in this session.
2. PGA TOUR Americas, [Bounce Back (stat 160)](https://www.pgatour.com/americas/stats/detail/160). Official definition: an over-par hole followed by an under-par hole. Different tour; no Americas players or averages used in PGA cohort.
3. PGA TOUR Champions, [Bounce Back (stat 160)](https://www.pgatour.com/pgatour-champions/stats/detail/160). Corroborates the definition, not used for PGA player rankings.
4. PGA TOUR, [Bounce Back: Scottie Scheffler's little-known superpower could win him U.S. Open](https://www.pgatour.com/article/news/latest/2025/06/09/scottie-scheffler-little-known-superpower-that-could-win-him-the-u-s-open-oakmont-major-championship-driver-swing), 2025-06-09. PGA-specific context and historical tour averages. Illustrates the relevance of next-hole difficulty; not a causal proof.
5. FOX Sports, [Chris Gotterup scorecard, 2026 Open Championship](https://www.foxsports.com/golf/scorecard?id=4578&player=chris-gotterup). Secondary spot-check: round 4 holes 11 and 12, scores 5 on par 4 then 4 on par 5; this pair is a bounce-back provided those holes were played consecutively in that round. Not a season reconciliation.
6. GolfDB+ [model/metric catalog](https://github.com/Nickolai-Brennan/models-metrics/tree/main). Existing pressure index and ceiling/floor methodologies reviewed for overlap.
7. Synthetic deterministic fixture: examples/generate_fixture.py (version 1.0.0); 99 player-rounds, 1,782 hole records, 5 fictitious players, 4 rating-eligible. No live player data.

The published TOUR statistic supports the broad raw definition only. GolfDB+ 20-round and 20-opportunity thresholds, complete-round eligibility, denominator details and cohort rating are local design choices; official statistical parity remains unverified. No external numeric source observations are used in the synthetic rating cohort.
