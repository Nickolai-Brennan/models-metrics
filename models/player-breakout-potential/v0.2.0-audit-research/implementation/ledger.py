"""Source-preserving, target-specific historical event ledger.

An observed start is not verified official participation, a source SG total is
not verified field-adjusted SG, and a finish is not a world-ranking observation.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

CATEGORIES = ("sg_ott", "sg_app", "sg_arg", "sg_putt")
REQUIRED = {"player id", "tournament id", "date", "season", "n_rounds",
            "course", "Finish", "sg_total", *CATEGORIES}


def _finite_numeric(values: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(values, errors="coerce").astype(float)
    return numeric.where(np.isfinite(numeric))


def _source_id(values: pd.Series) -> pd.Series:
    # Preserve source namespace and identifiers; normalize integral floats
    # produced by CSV parsers, not unknown alphanumeric IDs or leading zeroes.
    normalized = values.astype("string").str.strip()
    normalized = normalized.str.replace(r"^([0-9]+)\.0+$", r"\1", regex=True)
    invalid = normalized.str.lower().isin(["", "nan", "none", "<na>", "inf", "-inf"])
    return normalized.mask(invalid)


def build_ledger(raw: pd.DataFrame, *, component_tolerance: float = 0.05):
    """Return (event ledger, audit) with independent coverage/eligibility flags.

    Key/date/season-invalid rows and every conflicting duplicate key are removed.
    Exact duplicates of the relevant source fields collapse to a single row.
    Recognized starts: valid identity, event completion date, season and 1-4
    recorded rounds. SG targets require 2-4 rounds (coverage proxy, not verified
    measured SG rounds) and finite total SG; component completeness and sum
    reconciliation are a separate flag. Recognized finishes require an observed
    start and positive integer place or CUT/MDF; missing, WD and DQ stay unknown.
    No future-derived first season or career stage is generated.
    """
    if not np.isfinite(component_tolerance) or component_tolerance < 0:
        raise ValueError("component_tolerance must be finite and nonnegative")
    missing = REQUIRED.difference(raw.columns)
    if missing:
        raise ValueError(f"Missing ledger columns: {sorted(missing)}")
    x = raw[sorted(REQUIRED)].rename(columns={
        "player id": "player", "tournament id": "event",
        "n_rounds": "rounds", "Finish": "finish",
    }).copy()
    x["player"] = _source_id(x.player)
    x["event"] = _source_id(x.event)
    x["date"] = pd.to_datetime(x.date, errors="coerce", utc=True).dt.tz_localize(None).dt.normalize()
    x["season"] = _finite_numeric(x.season)
    x["rounds"] = _finite_numeric(x.rounds)
    x["course"] = x.course.astype("string").str.strip()
    x["finish"] = x.finish.astype("string").str.strip().str.upper()
    for col in ("sg_total", *CATEGORIES):
        x[col] = _finite_numeric(x[col])

    season_valid = x.season.notna() & (x.season >= 1) & (x.season % 1 == 0)
    bad_key = x[["player", "event", "date"]].isna().any(axis=1) | ~season_valid
    # Check duplicate keys even if a row has invalid date/season. Otherwise one
    # surviving copy could silently become authoritative.
    id_rows = x.loc[x.player.notna() & x.event.notna()].copy()
    unique = id_rows.drop_duplicates()
    conflicting = unique.duplicated(["player", "event"], keep=False)
    conflict_keys = set(map(tuple, unique.loc[conflicting, ["player", "event"]].to_numpy()))
    is_conflict = pd.Series(
        [tuple(k) in conflict_keys for k in x[["player","event"]].to_numpy()],
        index=x.index,
        dtype=bool,
    )
    # Also reject event IDs that resolve to multiple valid completion dates;
    # no event-date selection from performance outcomes.
    event_date_counts = x.loc[~bad_key].groupby("event").date.nunique()
    conflicting_events = set(event_date_counts.index[event_date_counts > 1])
    is_event_date_conflict = x.event.isin(conflicting_events)

    usable_keys = x.loc[~bad_key & ~is_conflict & ~is_event_date_conflict].copy()
    duplicate_copies = int(usable_keys.duplicated().sum())
    ledger = usable_keys.drop_duplicates().copy()
    ledger["season"] = ledger.season.astype(int)
    ledger["start_valid"] = ledger.rounds.isin([1, 2, 3, 4])
    ledger["sg_valid"] = ledger.start_valid & ledger.rounds.isin([2,3,4]) & ledger.sg_total.notna()
    all_components = ledger[list(CATEGORIES)].notna().all(axis=1)
    reconcile = all_components & ledger.sg_total.notna() & (
        (ledger[list(CATEGORIES)].sum(axis=1) - ledger.sg_total).abs()
        <= component_tolerance + 1e-12
    )
    ledger["components_valid"] = ledger.sg_valid & reconcile
    # Positive integral rank: only decimal digits, optionally T prefix (tie).
    # Numeric input 5.0 is an integral observed finishing position, so permit it.
    rank = _finite_numeric(ledger.finish.str.replace(r"^T", "", regex=True))
    valid_rank = rank.notna() & (rank >= 1) & (rank % 1 == 0)
    valid_cut = ledger.finish.isin(["CUT", "MDF"])
    ledger["finish_valid"] = ledger.start_valid & (valid_rank | valid_cut)
    ledger["finish_pos"] = rank.where(ledger.finish_valid & valid_rank)
    ledger["top25"] = np.where(
        ledger.finish_valid, (valid_rank & (rank <= 25)).astype(float), np.nan
    )
    ledger = ledger.sort_values(["player","date","event"]).reset_index(drop=True)
    start = ledger.start_valid
    sg = ledger.sg_valid
    comp = ledger.components_valid
    fin = ledger.finish_valid
    audit = {
        "raw_rows": int(len(raw)),
        "invalid_key_date_season_rows": int(bad_key.sum()),
        "conflicting_player_event_keys": int(len(conflict_keys)),
        "conflicting_player_event_rows": int(is_conflict.sum()),
        "conflicting_event_date_ids": int(len(conflicting_events)),
        "conflicting_event_date_rows": int(is_event_date_conflict.sum()),
        "quarantined_key_rows_union": int((bad_key | is_conflict | is_event_date_conflict).sum()),
        "exact_duplicate_copies_collapsed": duplicate_copies,
        "ledger_rows": int(len(ledger)),
        "start_valid_rows": int(start.sum()),
        "invalid_round_count_rows": int((~start).sum()),
        "sg_valid_rows": int(sg.sum()),
        "components_valid_rows": int(comp.sum()),
        "finish_valid_rows": int(fin.sum()),
        "sg_without_complete_components_rows": int((sg & ~comp).sum()),
        "sg_without_finish_rows": int((sg & ~fin).sum()),
        "finish_without_sg_rows": int((fin & ~sg).sum()),
        "finish_without_reconciled_components_rows": int((fin & ~comp).sum()),
        "all_three_valid_rows": int((sg & comp & fin).sum()),
        "coverage_of_observed_starts": {
            "sg": float(sg.sum()/start.sum()) if start.any() else None,
            "components": float(comp.sum()/start.sum()) if start.any() else None,
            "finish": float(fin.sum()/start.sum()) if start.any() else None,
        },
    }
    return ledger, audit


# Same return convention as v0.1 model.clean, but a deliberately different
# eligibility contract. Consumers must explicitly use the relevant mask.
clean = build_ledger

# Explicit v2 adapter API.
clean_ledger = build_ledger
