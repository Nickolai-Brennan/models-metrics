"""Calendar-time, event-date-level trajectory components.

Input event means must have comparable metric definitions. Calendar date is
only a proxy for availability: callers must first filter by actual publication
and revision timestamps in production. No rows dated >= cutoff are eligible.

Given y in SG/round, slope is in SG/round per 30-day month and curvature in
SG/round per month squared. Standard errors are descriptive approximations
under independent event-date residual assumptions; not prediction intervals.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np


@dataclass(frozen=True)
class Trajectory:
    slope: float = np.nan
    curvature: float = np.nan
    slope_se: float = np.nan
    curvature_se: float = np.nan
    current_level: float = np.nan
    n_dates: int = 0
    span_days: float = 0.
    effective_n: float = 0.


@dataclass(frozen=True)
class WindowChange:
    recent_mean: float = np.nan
    prior_mean: float = np.nan
    change: float = np.nan
    trend_per_30d: float = np.nan
    change_se: float = np.nan
    shrunk_change: float = np.nan
    recent_n_dates: int = 0
    prior_n_dates: int = 0
    recent_effective_n: float = 0.
    prior_effective_n: float = 0.
    shrink_factor: float = np.nan


def _event_dates(dates, values, rounds, cutoff, max_days=180, weight_cap=4.):
    """One independent-ish cluster per date, capping the date weight."""
    if not np.isfinite(weight_cap) or weight_cap <= 0 or max_days <= 0:
        raise ValueError("weight_cap and max_days must be positive")
    cut = np.datetime64(cutoff, "D")
    if np.isnat(cut):
        raise ValueError("cutoff must be a valid calendar date")
    dates = np.asarray(dates, dtype="datetime64[D]")
    vals, rnd = np.asarray(values), np.asarray(rounds)
    if dates.ndim != 1 or vals.ndim != 1 or rnd.ndim != 1 or not (
        len(dates) == len(vals) == len(rnd)
    ):
        raise ValueError("dates, values and rounds must be equal-length 1d sequences")
    eligible = (~np.isnat(dates)) & (dates < cut) & (
        dates >= cut - np.timedelta64(int(max_days), "D")
    )
    # Filter historical records before parsing observations/weights.
    d = dates[eligible]
    y = vals[eligible].astype(float)
    w = rnd[eligible].astype(float)
    valid = np.isfinite(y) & np.isfinite(w) & (w > 0)
    d,y,w = d[valid], y[valid], np.minimum(w[valid],weight_cap)
    unique = np.unique(d)
    if len(unique) == 0:
        return np.array([],float), np.array([],float), np.array([],float)
    times = (unique - cut).astype("timedelta64[D]").astype(float)
    # Aggregate same date and cap total cluster weight; do not claim rounds
    # or multiple same-date rows are independent measurements.
    yy = np.array([np.average(y[d == day],weights=w[d == day]) for day in unique])
    ww = np.array([min(weight_cap,w[d == day].sum()) for day in unique])
    return times, yy, ww


def _effective_n(weights):
    return float(weights.sum()**2 / np.dot(weights,weights)) if len(weights) else 0.


def _weighted_fit(x,y,w,degree):
    """Solve WLS using calendar time in 30-day units relative to cutoff."""
    a = np.column_stack([x**j for j in range(degree+1)])
    aw = a*np.sqrt(w[:,None])
    yw = y*np.sqrt(w)
    coef, _, rank, singular = np.linalg.lstsq(aw,yw,rcond=None)
    if rank < degree+1 or not len(singular) or singular[-1]/singular[0] < 1e-7:
        return None,None
    # Model-based approximate error uses effective date count, not rounds.
    # WLS assumes inverse variance proportional to capped date weights.
    df = _effective_n(w)-len(coef)
    if df > 0:
        res = yw-aw@coef
        covariance = np.dot(res,res)/df * np.linalg.pinv(aw.T @ aw)
        stderr = np.sqrt(np.maximum(0.,np.diag(covariance)))
    else:
        stderr = np.full(len(coef),np.nan)
    return coef,stderr


def fit_trajectory(dates, values, rounds, cutoff, max_days=180, weight_cap=4.,
                   slope_min_dates=3, slope_min_span=30., slope_min_effective_n=3.,
                   curvature_min_dates=6, curvature_min_span=60.,
                   curvature_min_effective_n=5.) -> Trajectory:
    """Calendar slope b from y=a+bx, curvature 2c from y=a+bx+cx².

    Linear slope remains the reported trend when curvature is available.
    current_level is the linear extrapolated level at cutoff, not a future
    forecast. Insufficient estimates are NaN with coverage diagnostics.
    """
    d,y,w = _event_dates(dates,values,rounds,cutoff,max_days,weight_cap)
    n=len(d)
    span=float(np.ptp(d)) if n else 0.
    neff=_effective_n(w)
    out={"n_dates":n,"span_days":span,"effective_n":neff}
    if n >= slope_min_dates and span >= slope_min_span and neff+1e-12 >= slope_min_effective_n:
        b,se = _weighted_fit(d/30.,y,w,1)
        if b is not None:
            out.update(current_level=float(b[0]),slope=float(b[1]),slope_se=float(se[1]))
    if n >= curvature_min_dates and span >= curvature_min_span and neff+1e-12 >= curvature_min_effective_n:
        b,se = _weighted_fit(d/30.,y,w,2)
        if b is not None:
            out.update(curvature=float(2*b[2]),curvature_se=float(2*se[2]))
    return Trajectory(**out)


def _mean_var(d,y,w):
    """Between-date variance and approximate variance of weighted mean.

    Kish effective N accounts for unequal weights, not serial dependence.
    """
    if len(d)==0:
        return np.nan,np.nan,np.nan,0.
    m=float(np.average(y,weights=w))
    day=float(np.average(d,weights=w))
    n=_effective_n(w)
    denom=w.sum()-np.dot(w,w)/w.sum()
    if denom <= 0 or n <= 1:
        return m,day,np.nan,n
    v=float(np.dot(w,(y-m)**2)/denom)
    return m,day,v/n,n


def disjoint_window_change(dates, values, rounds, cutoff, window_days=90,
                           min_dates=3, min_effective_n=2.5, prior_scale=.5,
                           weight_cap=4.) -> WindowChange:
    """Disjoint recent-vs-prior change, each window window_days long.

    prior_scale=.5 is SD of an explicit research-only N(0, prior_scale²)
    prior on changes, in y units. Posterior-style shrink = τ²/(τ²+SE²);
    prior is not fitted golf evidence; estimate from training data only in
    production. Error estimate is date-level, not shot-level.
    """
    if not np.isfinite(prior_scale) or prior_scale<=0:
        raise ValueError("prior_scale must be finite and positive")
    d,y,w=_event_dates(dates,values,rounds,cutoff,2*window_days,weight_cap)
    recent=d>=-window_days
    earlier=~recent
    rr,qq=int(recent.sum()),int(earlier.sum())
    r,dr,vr,nr=_mean_var(d[recent],y[recent],w[recent])
    q,dq,vq,nq=_mean_var(d[earlier],y[earlier],w[earlier])
    out={"recent_n_dates":rr,"prior_n_dates":qq,
         "recent_effective_n":nr,"prior_effective_n":nq}
    if rr>=min_dates and nr+1e-12>=min_effective_n:
        out["recent_mean"]=r
    if qq>=min_dates and nq+1e-12>=min_effective_n:
        out["prior_mean"]=q
    if "recent_mean" not in out or "prior_mean" not in out:
        return WindowChange(**out)
    delta=r-q
    # Actual calendar centroid distance; not nominal window length.
    out.update(change=delta,trend_per_30d=float(delta*30/(dr-dq)))
    if np.isfinite(vr) and np.isfinite(vq):
        variance=vr+vq
        shrink=prior_scale**2/(prior_scale**2+variance)
        out.update(change_se=float(np.sqrt(variance)),
                   shrunk_change=float(delta*shrink),shrink_factor=float(shrink))
    return WindowChange(**out)


def peer_midrank(values, min_peers=25):
    """Endpoint-adjusted tied rank [0,1], missing/insufficient cohort => NaN.

    Formula (number below + .5*(tie count-1))/(n-1). Require min_peers finite
    values including self; all ties yield .5. Caller ensures same-date cohort.
    """
    if type(min_peers) is not int or min_peers < 2:
        raise ValueError("min_peers must be an integer >= 2")
    x=np.asarray(values,float)
    if x.ndim!=1:
        raise ValueError("values must be 1d")
    out=np.full(len(x),np.nan)
    valid=np.isfinite(x)
    n=int(valid.sum())
    if n<min_peers:
        return out
    vals,counts=np.unique(x[valid],return_counts=True)
    below=np.cumsum(counts)-counts
    ranks=(below+.5*(counts-1))/(n-1)
    out[valid]=ranks[np.searchsorted(vals,x[valid])]
    return out
