# GolfDB+ Player Breakout Potential Model v0.2.0
**2026-12-19 | GDB_MODEL_BPM_001 | AUDIT RESEARCH — NOT DEPLOYABLE**

Three independent reviewers (statistical, mathematical, data science) challenged v0.1.0. This revision fixes research design and implementation deficiencies, not proven predictive performance. The 2015–2022 archive was reused, including the already inspected 2021–2022 period. No untouched test is available. Actual prospect/rookie status, common-reference SG, rankings, physical and psychological measurements remain unverified.

- [Independent audit and improvement loop](audit.md)
- [Methodology and formulas](methodology.md)
- [Data dictionary](data-dictionary.md)
- [Worked example](walkthrough.md)
- [Evaluation and release gates](validation.md)
- [Source register](sources.md)
- [Historical aggregate diagnostics](examples/historical_diagnostics.json)
- [Candidate trait register (v0.1, hypotheses only)](../trait-register.md)
- Implementation: [model](implementation/model_v2.py), [ledger](implementation/ledger.py), [trajectory](implementation/trajectory.py), [evaluation](implementation/evaluation.py)
- Four test modules in tests/.

## Reproduce
Python 3.12, from this folder:
```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python implementation/model_v2.py "/authorized/path/ASA All PGA Raw Data - Tourn Level.csv" --output examples/historical_diagnostics.json
```
The original dataset is not redistributed. No live player probabilities are issued; archive IDs are not verified PGA TOUR master IDs. All parameters are fixed research choices pending preregistration and new data.
