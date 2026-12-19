# Source register (accessed 2026-12-19)

- Mark Broadie (2012), [Assessing Golfer Performance on the PGA TOUR](https://business.columbia.edu/faculty/research/assessing-golfer-performance-pga-tour), Interfaces 42. Supports SG decomposition. Does not validate this breakout model.
- PGA TOUR, [Most improved players: a look at those who made a leap in the stats](https://www.pgatour.com/article/news/latest/2020/05/26/most-improved-players-pga-tour-strokes-gained). Distinguishes field-relative SG and ShotLink coverage. Supports monitoring changes across seasons, not these thresholds.
- Data Golf, [Projecting golfers' careers](https://datagolf.com/projecting-careers-blog/). Historical age, experience and prior-skill interactions motivate candidate features; not copied weights or model coefficients.
- Data Golf, [Skill estimates FAQ](https://datagolf.com/frequently-asked-questions?pubDate=20250717). Recency, reference fields and category coverage limitations.
- PGA TOUR, [Smash Factor stat 2403](https://www.pgatour.com/stats/detail/02403). Valid radar ratio ball speed / clubhead speed for eligible drives; proposed physical source only.
- PGA TOUR, [Official rookies / rookie definition](https://pgatour.com/pages/players/rookies). Official membership-based rookie definition; use version applicable to each season, not first appearance.
- PGA TOUR, [University eligibility](https://www.pgatour.com/eligibility/pga-tour-university). Official college pathway and WAGR-linked ranking; future prospect input only.
- OWGR, [Ranking explained](https://www.owgr.com/how-the-ranking-works) and [FAQ](https://www.owgr.com/faq). Ranking/field rating methodology; official historical snapshots still needed, not interchangeable with tournament finishes.
- PGA TOUR, [Fitzpatrick statistics and strategy](https://www.pgatour.com/article/news/tour-insider/2021/04/13/he-leaves-no-stone-unturned-matt-fitzpatrick-dives-deep-into-stats-to-get-the-most-from-his-game). Illustrative documented strategic adjustment; not evidence that any trait predicts all players.
- GolfDB+ authorized Library source: ASA All PGA Raw Data - Tourn Level.csv; source path GolfDB+/Raw Incoming Data; 36,864 rows, seasons 2015–2022, latest event date 2022-06-05. SHA-256 in historical_evaluation.json. Source provider/collection methodology, field adjustment and measured round coverage not independently verified; exploratory only. No raw records published.
- Prior metric: [Player Bounce-Back Rate](../../metrics/p.bounce_back_rate/README.md). Candidate behavioral metric; not integrated until hole-order data is verified.

All proposed weights, thresholds and formulas except named standard definitions are GolfDB+ research choices. No external provider methodology is claimed to validate the exact model.
