"""Evaluation primitives for the GolfDB+ breakout research model.

All scores must be evaluated on one fixed candidate/label population. The
cluster bootstrap is a paired, player-cluster resampling sensitivity check;
it does not by itself account for shared weather, course or calendar shocks.
"""
from __future__ import annotations

import math
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score


def _validate_scores(y, p):
    """Return finite one-dimensional binary labels and probability arrays."""
    labels = np.asarray(y, dtype=float)
    scores = np.asarray(p, dtype=float)
    if labels.ndim != 1 or scores.ndim != 1 or len(labels) != len(scores) or len(labels) == 0:
        raise ValueError("y and p must be nonempty, equal-length 1D arrays")
    if not np.isfinite(labels).all() or not np.isin(labels, (0.0, 1.0)).all():
        raise ValueError("y must contain only finite binary outcomes")
    if not np.isfinite(scores).all() or (scores < 0).any() or (scores > 1).any():
        raise ValueError("p must contain finite probabilities in [0, 1]")
    return labels, scores


def _dates(values, n=None):
    days = pd.DatetimeIndex(pd.to_datetime(values, errors="raise", utc=True)).normalize()
    if days.hasnans or (n is not None and len(days) != n):
        raise ValueError("Snapshot dates must be valid and match the observations")
    return days


def datewise_topk_lift(y, p, dates, *, fraction=.10, min_date_size=10):
    """Date-relative top-k lift, with fractional nomination of boundary ties.

    Each eligible date contributes k=ceil(fraction*n) expected nominations
    from n observed, evaluable rows. Scores that tie at the k-th boundary
    share the remaining slots equally. The denominator for lift is the sum
    of expected positives under random selection of k rows *within each date*;
    this avoids conflating unequal date sizes and changing prevalence. Dates
    below min_date_size are excluded and counted. No eligible positives implies
    undefined lift, returned as None rather than zero.
    """
    labels, scores = _validate_scores(y, p)
    days = _dates(dates, len(labels))
    if not 0 < fraction <= 1 or int(min_date_size) != min_date_size or min_date_size < 1:
        raise ValueError("fraction must be in (0,1] and min_date_size a positive integer")
    data = pd.DataFrame({"date": days, "y": labels, "p": scores})
    totals = {"eligible_dates": 0, "skipped_dates": 0, "eligible_rows": 0, "skipped_rows": 0,
              "nominated_count": 0, "expected_nominated_positives": 0.0,
              "random_expected_positives": 0.0}
    by_date = []
    for day, frame in data.groupby("date", sort=True):
        n = len(frame)
        if n < min_date_size:
            totals["skipped_dates"] += 1
            totals["skipped_rows"] += n
            continue
        k = min(n, max(1, math.ceil(fraction*n - 1e-12)))
        ps = frame.p.to_numpy()
        ys = frame.y.to_numpy()
        boundary = np.partition(ps, n-k)[n-k]
        above = ps > boundary
        tied = ps == boundary
        tie_share = (k - int(above.sum())) / int(tied.sum())
        nominated_pos = float(ys[above].sum() + tie_share * ys[tied].sum())
        random_pos = float(k * np.mean(ys))
        totals["eligible_dates"] += 1
        totals["eligible_rows"] += n
        totals["nominated_count"] += k
        totals["expected_nominated_positives"] += nominated_pos
        totals["random_expected_positives"] += random_pos
        by_date.append({"date": day.strftime("%Y-%m-%d"), "rows": n, "k": k,
                        "boundary": float(boundary), "tie_count": int(tied.sum()),
                        "tie_share": float(tie_share),
                        "expected_nominated_positives": nominated_pos,
                        "random_expected_positives": random_pos})
    k = totals["nominated_count"]
    pos = totals["expected_nominated_positives"]
    expected = totals["random_expected_positives"]
    return {**totals, "fraction": fraction, "min_date_size": int(min_date_size),
            "precision": pos/k if k else None,
            "random_precision": expected/k if k else None,
            "lift": pos/expected if expected > 0 else None,
            "by_date": by_date}


def calibration_bins(y, p, *, bins=10):
    """Fixed-width reliability data; p=1 is included in the last bin."""
    labels, scores = _validate_scores(y, p)
    if int(bins) != bins or bins < 1:
        raise ValueError("bins must be a positive integer")
    bins = int(bins)
    assignment = np.minimum((scores*bins).astype(int), bins-1)
    rows = []
    for i in range(bins):
        mask = assignment == i
        n = int(mask.sum())
        rows.append({"low": i/bins, "high": (i+1)/bins, "n": n,
                     "observed": float(labels[mask].mean()) if n else None,
                     "predicted": float(scores[mask].mean()) if n else None})
    ece = sum(r["n"]*abs(r["observed"]-r["predicted"]) for r in rows if r["n"])/len(labels)
    return {"bins": rows, "ece": ece,
            "mean_predicted": float(scores.mean()), "mean_observed": float(labels.mean()),
            "mean_prediction_error": float(scores.mean()-labels.mean())}


def metrics(y, p, dates, *, fraction=.10, min_date_size=10, bins=10):
    """Proper scoring, discrimination and date-relative nomination diagnostic."""
    labels, scores = _validate_scores(y, p)
    clipped = np.clip(scores, 1e-15, 1-1e-15)  # finite log score for exact 0 or 1
    lift_info = datewise_topk_lift(labels, scores, dates, fraction=fraction,
                                  min_date_size=min_date_size)
    reliability = calibration_bins(labels, scores, bins=bins)
    return {"n": len(labels), "positives": int(labels.sum()),
            "prevalence": float(labels.mean()),
            "brier": float(np.mean((scores-labels)**2)),
            "log_loss": float(np.mean(-labels*np.log(clipped)-(1-labels)*np.log1p(-clipped))),
            "auroc": float(roc_auc_score(labels, scores)) if np.unique(labels).size == 2 else None,
            "average_precision": float(average_precision_score(labels, scores)) if labels.sum() else None,
            "top_decile_lift": lift_info["lift"], "datewise_lift": lift_info,
            "calibration": reliability["bins"], "ece": reliability["ece"],
            "mean_predicted": reliability["mean_predicted"],
            "mean_prediction_error": reliability["mean_prediction_error"]}


def paired_cluster_bootstrap_brier(y, candidate, baseline, players, *, n_boot=2000,
                                    seed=19, alpha=.05):
    """Resample entire player trajectories for paired Brier-loss difference.

    Point and replicate estimates are row-weighted means. Candidate and
    comparator must predict the same rows and labels; negative means candidate
    has lower Brier loss. This interval is conditional on trained predictions
    and observed rows and is not an independent temporal generalization bound.
    """
    labels, cand = _validate_scores(y, candidate)
    _, base = _validate_scores(labels, baseline)
    ids = np.asarray(players, dtype=object)
    if ids.ndim != 1 or ids.size != labels.size or pd.isna(ids).any():
        raise ValueError("players must contain nonmissing identifiers for every row")
    if int(n_boot) != n_boot or n_boot < 1 or not 0 < alpha < 1:
        raise ValueError("n_boot must be a positive integer and alpha in (0,1)")
    codes, _ = pd.factorize(ids, sort=True)
    n_clusters = int(codes.max())+1
    differences = (cand-labels)**2-(base-labels)**2
    point = float(differences.mean())
    out = {"difference": point, "n": len(labels), "clusters": n_clusters,
           "n_boot": int(n_boot), "seed": int(seed), "alpha": alpha,
           "ci_low": None, "ci_high": None,
           "interval_status": "insufficient_clusters" if n_clusters < 2 else "exploratory"}
    if n_clusters < 2:
        return out
    sums = np.bincount(codes, weights=differences)
    counts = np.bincount(codes)
    rng = np.random.default_rng(seed)
    replicates = np.empty(int(n_boot), dtype=float)
    for b in range(int(n_boot)):
        selected = rng.integers(0, n_clusters, size=n_clusters)
        replicates[b] = sums[selected].sum()/counts[selected].sum()
    lo, hi = np.quantile(replicates, (alpha/2, 1-alpha/2))
    return {**out, "ci_low": float(lo), "ci_high": float(hi)}


def chronological_purged_split(dates, horizon_days, train_end="2019-01-01",
                                validation_end="2021-01-01",
                                archive_end_exclusive=None):
    """Nonoverlapping label windows across chronological split boundaries.

    Each future label covers [snapshot_date, snapshot_date+horizon_days).
    Equal end-to-next-start is allowed; crossing labels are purged. If an
    archive exclusive end is supplied, right-censored windows are excluded.
    These masks depend only on dates, not labels or outcome coverage.
    """
    days = _dates(dates)
    if int(horizon_days) != horizon_days or horizon_days <= 0:
        raise ValueError("horizon_days must be a positive integer")
    train_cut, validation_cut = _dates([train_end, validation_end])
    if train_cut >= validation_cut:
        raise ValueError("train_end must precede validation_end")
    end = days + pd.to_timedelta(int(horizon_days), unit="D")
    right_censored = np.asarray(end > _dates([archive_end_exclusive])[0]) if archive_end_exclusive is not None else np.zeros(len(days),dtype=bool)
    train = np.asarray((days < train_cut) & (end <= train_cut)) & ~right_censored
    val = np.asarray((days >= train_cut) & (days < validation_cut) & (end <= validation_cut)) & ~right_censored
    test = np.asarray(days >= validation_cut) & ~right_censored
    purged = ~train & ~val & ~test & ~right_censored
    return {"train": train, "validation": val, "test": test, "purged": purged,
            "right_censored": right_censored}
