# GolfDB+ Player Breakout Potential Model
**ID:** GDB_MODEL_BPM_001 · **Version:** 0.1.0-research · **Date:** 2026-12-19

**RESEARCH DRAFT — NOT DEPLOYABLE.** Historical event-proxy backtest executed; full intended population, common-reference SG, OWGR ranks, physical and behavioral trait validation pending. The owner approved publication of a research draft. Do not interpret reported backtest as performance for genuine rookies, amateur prospects, or qualifying players.

## Independent audit and newer research revision
See [v0.2.0 audit research](v0.2.0-audit-research/README.md) for the three-agent review, corrected forward targets, trajectory and data-quality implementation, and 32 passing tests. This supersedes the v0.1 research design, not a claim of proven predictive superiority. The original files remain available for reproducibility.

## Objective
Detect rapid, sustainable ascension among prospects, qualifiers, rookies and pros within their first five seasons. Horizon: 30/90/180 days. Outputs are separate probability targets for skill and competitive results, plus peer-relative hidden skill and growth indicators. Future world-ranking target and richer physical/behavioral predictors are specified but not validated. No live predictions generated. No claim of mental-state measurement.

## Package
- [Methodology and formulas](methodology.md)
- [80-trait research register](trait-register.md)
- [Data dictionary and ingestion requirements](data-dictionary.md)
- [Sources](sources.md)
- [Worked example](walkthrough.md)
- [Validation and optimization](validation.md)
- [Executable historical evaluation](implementation/model.py)
- [Observed aggregate historical report](examples/historical_evaluation.json)
- [Synthetic tests](tests/test_model.py)
- [Dependency versions](requirements.txt)

## Reproduce
Use the authorized GolfDB+ historical tournament CSV (do not publish the source rows). Python 3.12.
```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python implementation/model.py "/path/to/ASA All PGA Raw Data - Tourn Level.csv" --output /tmp/bpm-evaluation.json
```
The program is intentionally a fixed historical experiment, not a live scoring service. Its snapshot dates and splits are frozen. For production use a verified identity registry, date-versioned historical feature store, true comparable field strength, and prospect-specific trajectory training before deployment.
