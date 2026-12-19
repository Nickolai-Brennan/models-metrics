"""BPM v0.2 audit research prototype. Original holdout is spent, not fresh."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
from ledger import clean_ledger
from trajectory import fit_trajectory, disjoint_window_change, peer_midrank
from evaluation import metrics, paired_cluster_bootstrap_brier, chronological_purged_split

HORIZONS={30:(6,2),90:(12,3),180:(20,5)}
CATS=("sg_ott","sg_app","sg_arg","sg_putt")
BASE={
    "sg":["sg_current","sg_anchor","sg_recent_rounds","sg_anchor_rounds","recent_starts","start_rounds"],
    "finish":["finish_current","finish_anchor","finish_recent_n","finish_anchor_n","recent_starts","start_rounds"],
}
TREND=["sg_slope","sg_curvature","sg_slope_se","sg_window_velocity","sg_effective_n",
       "sg_recent_volatility","finish_recent","sg_recent_rounds"]
HIDDEN=[f"hidden_{c[3:]}" for c in CATS]+[f"persistent_{c[3:]}" for c in CATS]
ACTIVITY=["recent_starts","start_rounds","recency_days","hist_starts","observed_seasons"]
# Source lacks complete participation/measurement and official stage. This is assessability only.

def avg(g,col,weighted=True):
    return float(np.average(g[col],weights=g.rounds if weighted else None)) if len(g) else np.nan

def enough(g,nr,ne):
    return len(g)>=ne and int(g.rounds.sum())>=nr

def select(g,t,a,b):
    return g[(g.date>=t-pd.Timedelta(days=a))&(g.date<t-pd.Timedelta(days=b))]

def snapshot_features(g,t):
    """All input rows strictly before cutoff; masks are independent."""
    past=g[(g.date<t)&g.start_valid]
    if past.empty: return None
    first=int(past.season.min()); last=int(past.season.iloc[-1])
    # Newly observed in this archive ≠ debut. Never use future rows for stage.
    if first<2017 or not 1<=last-first+1<=5: return None
    hist=select(past,t,365,0); recent=select(past,t,90,0)
    anchor=select(past,t,365,90); prior=select(past,t,180,90)
    if not enough(hist,20,5) or not enough(recent,8,3): return None
    s={"observed_seasons":last-first+1,"recent_starts":len(recent),"hist_starts":len(hist),
       "start_rounds":int(hist.rounds.sum()),"recency_days":(t-past.date.max()).days}
    sg_r=recent[recent.sg_valid]; sg_a=anchor[anchor.sg_valid]; sg_h=hist[hist.sg_valid]
    f_r=recent[recent.finish_valid]; f_a=anchor[anchor.finish_valid]
    s["sg_ok"]=enough(sg_r,8,3) and enough(sg_a,12,3)
    s["finish_ok"]=len(f_r)>=3 and len(f_a)>=3
    s["sg_recent_rounds"]=int(sg_r.rounds.sum()); s["sg_anchor_rounds"]=int(sg_a.rounds.sum())
    s["finish_recent_n"]=len(f_r); s["finish_anchor_n"]=len(f_a)
    s["sg_recent"]=avg(sg_r,"sg_total");s["sg_anchor"]=avg(sg_a,"sg_total")
    # Shrink recent noisy skill toward disjoint older anchor with eight round-equivalents.
    # Fixed illustrative prior strength, not tuned on the reused holdout.
    weight=s["sg_recent_rounds"]
    s["sg_current"]=(weight*s["sg_recent"]+8*s["sg_anchor"])/(weight+8) if s["sg_ok"] else np.nan
    s["finish_recent"]=avg(f_r,"top25",False);s["finish_anchor"]=avg(f_a,"top25",False)
    n=len(f_r)
    s["finish_current"]=(n*s["finish_recent"]+4*s["finish_anchor"])/(n+4) if s["finish_ok"] else np.nan
    s["finish_ceiling_limited"]=bool(s["finish_ok"] and max(s["finish_current"],s["finish_anchor"])>.8+1e-12)
    s["sg_legacy_base"]=avg(sg_h,"sg_total")
    s["sg_recent_volatility"]=float(sg_r.sg_total.std(ddof=0)) if len(sg_r)>=3 else np.nan
    fit=fit_trajectory(sg_h.date,sg_h.sg_total,sg_h.rounds,t)
    change=disjoint_window_change(sg_h.date,sg_h.sg_total,sg_h.rounds,t)
    s.update(sg_slope=fit.slope,sg_curvature=fit.curvature,sg_slope_se=fit.slope_se,
             sg_effective_n=fit.effective_n,sg_window_velocity=change.trend_per_30d)
    for c in CATS:
        cr=recent[recent.components_valid]; cq=prior[prior.components_valid]
        s[c+"_now"]=avg(cr,c) if enough(cr,8,3) else np.nan
        s[c+"_prior"]=avg(cq,c) if enough(cq,8,3) else np.nan
    fq=prior[prior.finish_valid]
    s["finish_prior"]=avg(fq,"top25",False) if len(fq)>=3 else np.nan
    return s

def targets(g,t,s,h,archive_end):
    rounds,events=HORIZONS[h]; end=t+pd.Timedelta(days=h)
    if end>archive_end:
        return {f"{target}_{h}":np.nan for target in
                ("sg_assessed","finish_assessed","sg_forward","finish_forward","sg_legacy","sg_equal_event")}
    f=g[(g.date>=t)&(g.date<end)&g.start_valid]
    fs=f[f.sg_valid]; ff=f[f.finish_valid]
    # Label observability based on archive only, not proof of tournament participation.
    a_s=enough(fs,rounds,events); a_f=enough(ff,rounds,events)
    y={"sg_assessed":int(a_s),"finish_assessed":int(a_f),
       "sg_forward":np.nan,"finish_forward":np.nan,"sg_legacy":np.nan,"sg_equal_event":np.nan}
    if s["sg_ok"] and a_s:
        base=max(s["sg_current"],s["sg_anchor"])
        # Persistence check: both chronological halves of measured events above reference.
        # Not a latent-skill proof; label measures recorded performance.
        cut=len(fs)//2
        halves=fs.iloc[:cut],fs.iloc[cut:]
        y["sg_forward"]=int(avg(fs,"sg_total")-base>=.75-1e-12 and
                            all(avg(i,"sg_total")>=base-1e-12 for i in halves))
        y["sg_equal_event"]=int(avg(fs,"sg_total",False)-base>=.75-1e-12 and
                               all(avg(i,"sg_total",False)>=base-1e-12 for i in halves))
        y["sg_legacy"]=int(avg(fs,"sg_total")-s["sg_legacy_base"]>=.75-1e-12)
    if s["finish_ok"] and a_f and not s["finish_ceiling_limited"]:
        base=max(s["finish_current"],s["finish_anchor"])
        y["finish_forward"]=int(avg(ff,"top25",False)-base>=.20-1e-12)
    return {f"{k}_{h}":v for k,v in y.items()}

def add_hidden(df):
    """Named skill gaps only, matched finite peer set per date/skill/window."""
    for c in CATS:
        gap=f"hidden_{c[3:]}"; persist=f"persistent_{c[3:]}"
        df[gap]=np.nan;df[persist]=np.nan
        for _,group in df.groupby("date"):
            available=group[[c+"_now",c+"_prior","finish_recent","finish_prior"]].notna().all(axis=1)
            valid=group.loc[available]
            # Same cohort in both windows, min 25; no opportunistic max over four.
            if len(valid)<25: continue
            r=peer_midrank(valid[c+"_now"].values); q=peer_midrank(valid[c+"_prior"].values)
            f=peer_midrank(valid.finish_recent.values); fp=peer_midrank(valid.finish_prior.values)
            df.loc[valid.index,gap]=r-f
            df.loc[valid.index,persist]=((r>=.8)&(r-f>=.2-1e-12)&(q>=.8)&(q-fp>=.2-1e-12)).astype(float)
    return df

def assemble(ledger):
    dates=pd.date_range("2017-01-01","2022-06-01",freq="MS")
    archive_end=ledger.date.max()+pd.Timedelta(days=1)
    rows=[]
    for pid,g in ledger.groupby("player",sort=False):
        g=g.sort_values(["date","event"])
        if g[g.start_valid].empty or int(g[g.start_valid].season.iloc[0])<2017: continue
        for t in dates:
            s=snapshot_features(g,t)
            if s is None: continue
            row={"player":str(pid),"date":t,**s}
            for h in HORIZONS: row.update(targets(g,t,s,h,archive_end))
            rows.append(row)
    return add_hidden(pd.DataFrame(rows)) if rows else pd.DataFrame()

def model():
    return make_pipeline(SimpleImputer(strategy="median",add_indicator=True,keep_empty_features=True),
                         StandardScaler(),LogisticRegression(C=.1,max_iter=1000,random_state=19))

def fit_prob(train,score,label,cols):
    if train[label].nunique()<2: return np.repeat(float(train[label].mean()),len(score))
    return model().fit(train[cols],train[label]).predict_proba(score[cols])[:,1]

def eval_metrics(y,p,d):
    result=metrics(y,p,d,min_date_size=10)
    # Compact aggregate artifact: full per-date nomination rows are available via evaluation.py.
    result["datewise_lift"].pop("by_date",None)
    return result

def nonoverlapping_dates(dates,h):
    """Greedy chronological horizon spacing (no repeated future windows)."""
    days=pd.to_datetime(dates)
    selected=[]
    for t in sorted(days.unique()):
        t=pd.Timestamp(t)
        if not selected or (t-selected[-1]).days>=h:
            selected.append(t)
    return days.isin(selected).to_numpy()

def time_mask(d,h):
    return chronological_purged_split(d.date,h,archive_end_exclusive="2022-06-06")

def evaluate(df):
    report={}
    for h in HORIZONS:
        for kind in ("sg","finish"):
            label=f"{kind}_forward_{h}"; assessed=f"{kind}_assessed_{h}"
            # Coverage probability trained for eligible pre-cutoff feature population.
            eligible=df[df[kind+"_ok"] & (~df.finish_ceiling_limited if kind=="finish" else True)].copy()
            all_d=eligible.dropna(subset=[assessed]).copy()
            d=eligible.dropna(subset=[label]).copy()
            masks=time_mask(d,h)
            train=d[masks["train"]]; val=d[masks["validation"]]; test=d[masks["test"]]
            if min(len(train),len(val),len(test))==0 or train[label].nunique()<2:
                report[label]={"status":"insufficient","train_n":len(train),"val_n":len(val),"test_n":len(test)}; continue
            candidates={"level":BASE[kind],"trajectory":list(dict.fromkeys(BASE[kind]+TREND)),
                        "hidden":list(dict.fromkeys(BASE[kind]+TREND+HIDDEN))}
            valid={}
            for name,cols in candidates.items():
                p=fit_prob(train,val,label,cols);valid[name]=eval_metrics(val[label],p,val.date)
            winner=min(valid,key=lambda n:valid[n]["brier"])
            fit=pd.concat([train,val])
            p_constant=np.repeat(float(fit[label].mean()),len(test))
            preds={name:fit_prob(fit,test,label,cols) for name,cols in candidates.items()}
            m={name:eval_metrics(test[label],p,test.date) for name,p in preds.items()}
            # This date range was already seen in v0.1. These are diagnostics, NOT new holdout.
            pair={name:paired_cluster_bootstrap_brier(test[label],preds[name],preds["level"],test.player,
                                                n_boot=1000,seed=19) for name in ("trajectory","hidden")}
            pair_constant=paired_cluster_bootstrap_brier(test[label],preds[winner],p_constant,test.player,n_boot=1000,seed=19)
            spaced=nonoverlapping_dates(test.date,h)
            spacing={"dates":int(test.loc[spaced,"date"].nunique()),"n":int(spaced.sum()),
                     "positives":int(test.loc[spaced,label].sum()),
                     "constant_brier":float(np.mean((p_constant[spaced]-test.loc[spaced,label])**2)),
                     "level_brier":float(np.mean((preds["level"][spaced]-test.loc[spaced,label])**2)),
                     "selected_brier":float(np.mean((preds[winner][spaced]-test.loc[spaced,label])**2))}
            cm=time_mask(all_d,h)
            a_fit=all_d[cm["train"]|cm["validation"]]; a_test=all_d[cm["test"]]
            coverage={}
            if len(a_fit) and len(a_test):
                p_a=fit_prob(a_fit,a_test,assessed,ACTIVITY)
                coverage={"assessability":eval_metrics(a_test[assessed],p_a,a_test.date),
                          "note":"Archive measurement sufficiency, not confirmed playing probability"}
                # Joint observation-and-breakout: y=0 if assessability=0. Not unobserved breakout=0.
                a_y=np.where(a_test[assessed].to_numpy()==1,a_test[label].fillna(0).to_numpy(),0)
                # Exclude any assessed samples with unobserved labels (e.g. ceiling limitation).
                known=(a_test[assessed].to_numpy()==0)|a_test[label].notna().to_numpy()
                p_b=fit_prob(fit,a_test,label,candidates[winner])
                coverage["joint_observed_breakout"]=eval_metrics(a_y[known],(p_a*p_b)[known],a_test.date[known])
            report[label]={"train_n":len(train),"validation_n":len(val),"selected":winner,"validation":valid,
                           "reused_test":m,"constant":eval_metrics(test[label],p_constant,test.date),
                           "test_players":int(test.player.nunique()),
                           "positive_test_players":int(test.loc[test[label]==1,"player"].nunique()),
                           "paired_brier_vs_level":pair,"selected_vs_constant":pair_constant,"nonoverlap_sensitivity":spacing,"coverage":coverage}
            if kind=="sg":
                report[label]["legacy_label_rate_same_rows"]=float(test[f"sg_legacy_{h}"].mean())
                report[label]["equal_event_label_agreement"]=float((test[label]==test[f"sg_equal_event_{h}"]).mean())
    return report

def static_skill_null():
    """Separate synthetic experiment: a stable skill can look like a breakout."""
    rng=np.random.default_rng(19); n=50000
    true=np.zeros(n); past=true+rng.normal(0,.7,n); future=true+rng.normal(0,.7,n)
    y=(future-past>=.75).astype(int)
    return {"n":n,"true_growth":0,"apparent_breakout_rate":float(y.mean()),
            "auc_baseline_only":float(roc_auc_score(y,-past)),
            "change_baseline_correlation":float(np.corrcoef(past,future-past)[0,1])}

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("csv",type=Path)
    parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
    ledger,audit=clean_ledger(pd.read_csv(args.csv))
    df=assemble(ledger)
    if df.empty: parser.error("no eligible snapshots")
    status={"version":"0.2.0-audit-research","data_sha256":hashlib.sha256(args.csv.read_bytes()).hexdigest(),
            "audit":audit,"snapshots":len(df),"players":int(df.player.nunique()),
            "named_hidden_coverage":{c:int(df[c].notna().sum()) for c in HIDDEN},
            "sg_eligible":int(df.sg_ok.sum()),"finish_eligible":int(df.finish_ok.sum()),
            "finish_ceiling_limited":int(df.finish_ceiling_limited.sum()),
            "synthetic_stationary_null":static_skill_null(),"evaluation":evaluate(df)}
    args.output.write_text(json.dumps(status,indent=2,allow_nan=False),encoding="utf-8")
if __name__=="__main__": main()
