# Player Bounce-Back Rate & Rating

- **Project:** GolfDB+
- **Metric ID:** players.bounce_back_rate
- **Companion:** players.bounce_back_rating
- **Version:** 1.0.0 (2026-12-19)
- **Status:** VERIFIED — deterministic formula and implementation; production season coverage and official-stat parity pending.
- **Grain:** player × tour × season × as-of date
- **Purpose:** measure immediate scoring recovery, not psychological attributes or causal resilience.
- **Outputs:** raw percentage (0–100, higher better), relative cohort rating (0–100, higher better), completed/excluded round counts, opportunities and successes.

Use 20 completed rounds season-to-date and at least one opportunity for the raw rate. Require 20 opportunities and at least two eligible players for the relative rating. The PGA TOUR publishes an over-par-to-under-par bounce-back statistic; the eligibility and rating rules here are GolfDB+ definitions, not claimed official parity.

## Reproduce (Python 3.10+; standard library only)

```bash
python examples/generate_fixture.py /tmp/bounceback.csv
python implementation/bounce_back.py /tmp/bounceback.csv --season 2026 --as-of 2026-12-19
python -m unittest discover -s tests -v
```

The example is synthetic. No actual 2026 player ratings have been generated.

- [Methodology and formula register](methodology.md)
- [Data dictionary](data-dictionary.md)
- [Source register](sources.md)
- [Worked walkthrough](walkthrough.md)
- [Validation and adjustments](validation.md)
- [Python reference implementation](implementation/bounce_back.py)
- [Fixture generator](examples/generate_fixture.py)
- [Expected fixture output](examples/expected_output.json)
- [Executable tests](tests/test_bounce_back.py)
