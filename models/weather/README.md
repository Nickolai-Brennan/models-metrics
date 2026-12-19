# Weather production preflight

Existing Linux host; self-hosted Open-Meteo archive with ERA5 populated; MinIO with TLS and a dedicated object-lock-enabled test bucket. No public hosted API fallback. Register a dedicated GitHub Actions runner with label golfdb-weather. Configure weather-staging environment variables and secrets as named in the workflow. Verify Waialae coordinates independently before setting SONY_COORDINATE_VERIFIED. Never commit credentials.

Run the manual Weather production preflight workflow. The tests check hourly coverage, units, UTC, uniqueness, and version-specific MinIO compliance retention. A retained probe remains for one day. A new version can still be written to a locked key: production readers must pin version IDs and SHA-256. Configure production retention separately after approval.

This is a preflight only, not the historical collector or deployment. No season-wide workflow is enabled. Before release integrate the Phase 2 collector with MinIO, cache course/date keys (provider, model, coordinate revision, variables), preserve raw responses, attribution, formula source hashes and immutable validation reports, and require 95% tee-time coverage as well as hourly coverage. Add cache/retry and shot timestamp reconciliation tests. Existing host access and actual archive availability remain unverified.
