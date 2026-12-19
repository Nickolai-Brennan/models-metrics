"""Exploratory GolfDB+ breakout model: event-level historical proxy only."""
from __future__ import annotations
import argparse
import json
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import brier_score_loss, roc_auc_score, average_precision_score

CATS = ["sg_ott", "sg_app", "sg_arg", "sg_putt"]
HORIZONS = {30:(6,2), 90:(12,3), 180:(20,5)}
SG_THRESHOLD = .75
FINISH_THRESHOLD = .20
BASIC = ["base_sg", "recent_sg", "sg_gain", "base_top25", "recent_top25"]
EXTRA = ["recent_rounds", "history_rounds", "observed_seasons", "sg_accel",
         "recent_volatility", "bad_event_rate", "good_event_rate", "top25_gap",
         "ball_gap", "elite_skill_gap", "peer_ott", "peer_app", "peer_arg", "peer_putt",
         "sg_ott_gain", "sg_app_gain", "sg_arg_gain", "sg_putt_gain",
         "putt_dependence", "positive_skill_count", "course_count"]

def clean(raw):
    """Quarantine both sides of conflicting keys, no identity guessing."""
    required = {"player id","tournament id","date","season","n_rounds","Finish",
                "sg_total", "course", *CATS}
    if not required.issubset(raw.columns):
        raise ValueError(f"Missing columns: {required-set(raw.columns)}")
    x=raw.drop(columns=["player"],errors="ignore").rename(columns={"player id":"player","tournament id":"event","n_rounds":"rounds"}).copy()
    x["date"]=pd.to_datetime(x.date,errors="coerce")
    duplicates=x.duplicated(["player","event"],keep=False)
    invalid=x[["player","event","date","season"]].isna().any(axis=1)
    first=x.loc[~invalid].groupby("player").season.min()
    # Preserve the first observed appearance before applying SG coverage filters.
    eligible=x.loc[~duplicates & ~invalid].copy()
    sgs=eligible[["sg_total",*CATS]].apply(pd.to_numeric,errors="coerce")
    missing=~np.isfinite(sgs).all(axis=1)
    mismatch=(sgs[CATS].sum(axis=1)-sgs.sg_total).abs()>.05
    round_invalid=~eligible.rounds.isin([2,3,4])
    finish=eligible.Finish.astype(str).str.strip().str.upper()
    finish_pos=pd.to_numeric(finish.str.replace(r"^T","",regex=True),errors="coerce")
    recognized=(finish_pos>=1)|(finish=="CUT")|(finish=="MDF")
    # Same-year results target uses top-25, not ranking or field-strength adjustment.
    eligible["top25"]=((finish_pos>=1)&(finish_pos<=25)).astype(float)
    bad=missing|mismatch|round_invalid|~recognized
    eligible=eligible.loc[~bad].copy()
    eligible["first_season"]=eligible.player.map(first)
    eligible["ball"]=eligible.sg_ott+eligible.sg_app
    audit={"raw_rows":len(x),"duplicate_rows_quarantined":int(duplicates.sum()),
           "invalid_keys":int(invalid.sum()),"missing_sg":int(missing.sum()),
           "sg_sum_mismatch":int((mismatch&~missing).sum()),
           "round_count_invalid":int(round_invalid.sum()),"unknown_finish":int((~recognized).sum()),
           "usable_rows":len(eligible),"usable_players":int(eligible.player.nunique()),
           "usable_events":int(eligible.event.nunique())}
    return eligible.sort_values(["player","date","event"]),audit

def mean(g,col):
    return float(np.average(g[col],weights=g.rounds))

def assemble(x):
    """Build monthly snapshots; date is assumed event completion, never future input."""
    snapshots=pd.date_range("2017-01-01","2022-06-01",freq="MS")
    maxdate=x.date.max()
    records=[]
    for pid,g in x.groupby("player",sort=False):
        first=int(g.first_season.iloc[0])
        # Two-season washout. Newly observed is NOT a verified rookie/debut.
        if first<2017: continue
        for t in snapshots:
            hist=g[(g.date<t)&(g.date>=t-pd.Timedelta(days=365))]
            if len(hist)==0 or hist.rounds.sum()<20: continue
            last_season=int(hist.season.iloc[-1])
            observed_seasons=last_season-first+1
            if not 1<=observed_seasons<=5: continue
            recent=hist[hist.date>=t-pd.Timedelta(days=90)]
            prev=hist[(hist.date<t-pd.Timedelta(days=90))&(hist.date>=t-pd.Timedelta(days=180))]
            if len(recent)<3 or recent.rounds.sum()<8: continue
            base=mean(hist,"sg_total"); rec=mean(recent,"sg_total")
            row={"player":pid,"date":t,"base_sg":base,"recent_sg":rec,"sg_gain":rec-base,
                 "base_top25":float(hist.top25.mean()),"recent_top25":float(recent.top25.mean()),
                 "recent_rounds":int(recent.rounds.sum()),"history_rounds":int(hist.rounds.sum()),
                 "observed_seasons":observed_seasons,"sg_accel":rec-mean(prev,"sg_total") if len(prev) else np.nan,
                 "recent_volatility":float(recent.sg_total.std(ddof=0)),
                 "bad_event_rate":float((recent.sg_total<-1).mean()),
                 "good_event_rate":float((recent.sg_total>1).mean()),
                 "ball":mean(recent,"ball"),"course_count":recent.course.nunique()}
            for c in CATS:
                row[c+"_recent"]=mean(recent,c)
                row[c+"_gain"]=row[c+"_recent"]-mean(hist,c)
            # Descriptive signal only: positive putting improvement compared to other components.
            row["putt_dependence"]=max(0.0,row["sg_putt_gain"])-max(0.0,row["sg_ott_gain"]+row["sg_app_gain"])
            row["positive_skill_count"]=sum(row[c+"_gain"]>0 for c in CATS)
            for h,(minimum_rounds,minimum_events) in HORIZONS.items():
                end=t+pd.Timedelta(days=h)
                future=g[(g.date>=t)&(g.date<end)]
                known=end<=maxdate+pd.Timedelta(days=1) and len(future)>=minimum_events and future.rounds.sum()>=minimum_rounds
                row[f"sg_{h}"]=int(mean(future,"sg_total")-base>=SG_THRESHOLD) if known else np.nan
                row[f"finish_{h}"]=int(float(future.top25.mean())-row["base_top25"]>=FINISH_THRESHOLD-1e-10) if known else np.nan
            records.append(row)
    if not records: return pd.DataFrame()
    df=pd.DataFrame(records)
    # Percentiles only among contemporaneous eligible archive proxy players; exact tie average.
    def peer(col):
        return df.groupby("date")[col].rank(method="average",pct=True)
    for c in CATS: df["peer_"+c[3:]]=peer(c+"_recent")
    finish_rank=peer("recent_top25")
    df["top25_gap"]=peer("recent_sg")-finish_rank
    df["ball_gap"]=peer("ball")-finish_rank
    df["elite_skill_gap"]=df[["peer_ott","peer_app","peer_arg","peer_putt"]].max(axis=1)-finish_rank
    return df

def estimator():
    return make_pipeline(SimpleImputer(strategy="median",add_indicator=True),
                         StandardScaler(),LogisticRegression(C=.1,max_iter=1000,random_state=19))

def metrics(y,p):
    y=np.asarray(y,dtype=int); p=np.asarray(p,float)
    k=max(1,int(np.ceil(len(y)*.1)))
    # Stable selection for ties; report order-dependence of constant baseline separately.
    at=np.argsort(-p,kind="stable")[:k]
    return {"n":len(y),"positives":int(y.sum()),"prevalence":float(y.mean()),
            "brier":float(brier_score_loss(y,p)),
            "auroc":float(roc_auc_score(y,p)) if len(set(y))==2 else None,
            "average_precision":float(average_precision_score(y,p)) if y.sum() else None,
            "top_decile_lift":float(y[at].mean()/y.mean()) if y.mean()>0 else None}

def evaluate(df):
    out={}
    for h in HORIZONS:
        for target in ("sg","finish"):
            label=f"{target}_{h}"; d=df.dropna(subset=[label]).copy()
            horizon=pd.to_timedelta(h,unit="D")
            end=d.date+horizon
            train=d[end<=pd.Timestamp("2019-01-01")]
            val=d[(d.date>=pd.Timestamp("2019-01-01"))&(end<=pd.Timestamp("2021-01-01"))]
            test=d[d.date>=pd.Timestamp("2021-01-01")]
            if min(len(train),len(val),len(test))==0 or train[label].nunique()<2:
                out[label]={"status":"insufficient"}; continue
            candidates={"recent":BASIC,"expanded":BASIC+EXTRA}
            vs={}
            for name,cols in candidates.items():
                m=estimator().fit(train[cols],train[label])
                vs[name]=metrics(val[label],m.predict_proba(val[cols])[:,1])
            winner=min(vs,key=lambda k:vs[k]["brier"])
            fit=pd.concat([train,val])
            result={"train_n":len(train),"validation":vs,"selected":winner,
                    "train_players":int(train.player.nunique()),"test_players":int(test.player.nunique()),
                    "test_constant":metrics(test[label],np.repeat(fit[label].mean(),len(test)))}
            for name,cols in candidates.items():
                m=estimator().fit(fit[cols],fit[label])
                result["test_"+name]=metrics(test[label],m.predict_proba(test[cols])[:,1])
                if name==winner:
                    result["selected_top_coefficients"]=sorted(
                        zip(list(m.named_steps["simpleimputer"].get_feature_names_out(cols)),map(float,m.named_steps["logisticregression"].coef_[0])),
                        key=lambda x:abs(x[1]),reverse=True)[:8]
            result["provisional_gate"]=(result["test_"+winner]["brier"]<=result["test_recent"]["brier"]+1e-12
                 and result["test_"+winner]["brier"]<result["test_constant"]["brier"]
                 and result["test_"+winner]["top_decile_lift"]>1
                 and result["test_"+winner]["positives"]>=20)
            out[label]=result
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv",type=Path); p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    raw=pd.read_csv(a.csv)
    x,audit=clean(raw); d=assemble(x)
    if d.empty: p.error("No eligible exploratory snapshots")
    result={"version":"0.1.0-research","source_sha256":hashlib.sha256(a.csv.read_bytes()).hexdigest(),
            "audit":audit,"snapshots":len(d),"proxy_players":int(d.player.nunique()),
            "target_coverage":{f"{t}_{h}":int(d[f"{t}_{h}"].notna().sum()) for h in HORIZONS for t in ["sg","finish"]},
            "evaluation":evaluate(d)}
    a.output.write_text(json.dumps(result,indent=2,allow_nan=False),encoding="utf-8")
if __name__=="__main__": main()
