# Sources and evidence
- Authorized GolfDB+ archive: ASA All PGA Raw Data - Tourn Level.csv, 2015–2022, 36,864 rows, SHA-256 a28e2c6c78376f5e61d40a6d87316c9e8481003724fb072d656fd01d87a2062e. Internal archive; no raw redistribution; methodology/coverage not sufficient to certify cross-tour common reference.
- Hyndman & Athanasopoulos, Forecasting: Principles and Practice, time-series cross-validation: https://otexts.com/fpp3/tscv.html — chronological rolling-origin evaluation, no future training.
- scikit-learn, probability calibration: https://scikit-learn.org/stable/modules/calibration.html — Brier/log loss, reliability curves; calibration requires independent data.
- Hyndman & Athanasopoulos, Holt's linear trend: https://otexts.com/fpp3/holt.html — distinction between level and trend; this implementation instead uses explicit WLS derivatives.
- See original [source register](../sources.md) for golf-specific source candidates. Trait hypotheses in [original registry](../trait-register.md) need independent empirical confirmation.
