# Historical coverage audit — 2026-12-19

Read-only MotherDuck audit of golfdb_plus:
```sql
SELECT 'round' AS entity,count(*) AS n FROM tracking.round
UNION ALL SELECT 'shot',count(*) FROM tracking.shot
UNION ALL SELECT 'event',count(*) FROM events.event
UNION ALL SELECT 'player_event',count(*) FROM tracking.player_event;
```
Results: round 0; shot 0; event 49; player_event 0.
Historical backtests are blocked on this database snapshot. No SG field exists in tracking.round. Do not substitute synthetic fixtures for historical evidence. Other archives have not been audited. Require verified player-event-round identities, chronological SG baselines, course geometry and conditions as applicable.
