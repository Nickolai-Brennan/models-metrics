# GolfDB+ Player Star Status
Version 0.1.0 · 2026-12-19 · Formula-tested, empirical validation pending.

A proposed 0–100 relative visibility rating for GolfDB+ player profiles. It measures audience attention and commercial presence. It does not measure playing ability. No real player scores have been certified.

## Run
```bash
python3 implementation/star_status.py examples/synthetic.json
python3 -m unittest discover -s tests -v
```

Python 3.10+ and the standard library suffice. See [methodology](methodology.md), [dictionary](data-dictionary.md), [sources](sources.md), [walkthrough](walkthrough.md) and [validation](validation.md).
