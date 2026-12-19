"""Synthetic checks for the revised target, assessability and data cutoff."""
import sys
from pathlib import Path
import unittest
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"implementation"))
from model_v2 import snapshot_features, targets, add_hidden, nonoverlapping_dates, static_skill_null, CATS
from ledger import clean_ledger

def sample(future=(1.8,1.8)):
    events=["2017-07-05","2017-08-06","2017-09-07","2017-10-15","2017-11-15","2017-12-15","2018-01-07","2018-01-21"]
    values=[0,0,0,1,1,1,*future]
    raw=pd.DataFrame([{"player id":1,"tournament id":i,"date":day,"season":int(day[:4]),"course":"C",
      "n_rounds":4,"Finish":"T40" if i<6 else "T10","sg_total":v,"sg_ott":v,
      "sg_app":0,"sg_arg":0,"sg_putt":0} for i,(day,v) in enumerate(zip(events,values))])
    return clean_ledger(raw)[0].sort_values("date")
T=pd.Timestamp("2018-01-01"); END=pd.Timestamp("2018-08-01")

class Integrated(unittest.TestCase):
    def test_forward_persistent_success(self):
        g=sample();s=snapshot_features(g,T)
        self.assertAlmostEqual(s["sg_current"],.6)
        self.assertEqual(targets(g,T,s,30,END)["sg_forward_30"],1)
    def test_old_baseline_not_enough(self):
        g=sample((1.1,1.1));s=snapshot_features(g,T)
        y=targets(g,T,s,30,END)
        self.assertEqual(y["sg_forward_30"],0)
    def test_one_hot_event_fails_persistence(self):
        g=sample((3.0,.0));s=snapshot_features(g,T)
        self.assertEqual(targets(g,T,s,30,END)["sg_forward_30"],0)
    def test_future_does_not_change_features(self):
        a=snapshot_features(sample(),T); b=snapshot_features(sample((9,-9)),T)
        pd.testing.assert_series_equal(pd.Series(a),pd.Series(b))
    def test_insufficient_activity_not_negative_breakout(self):
        g=sample().iloc[:-1];s=snapshot_features(g,T)
        y=targets(g,T,s,30,END)
        self.assertEqual(y["sg_assessed_30"],0);self.assertTrue(np.isnan(y["sg_forward_30"]))
    def test_right_censor(self):
        g=sample();s=snapshot_features(g,T)
        self.assertTrue(np.isnan(targets(g,T,s,30,T+pd.Timedelta(days=10))["sg_assessed_30"]))
    def test_hidden_small_peer_count(self):
        d=pd.DataFrame([{"date":T,"finish_recent":.1,"finish_prior":.2,
          **{c+"_now":i for c in CATS},**{c+"_prior":i for c in CATS}} for i in range(24)])
        self.assertTrue(add_hidden(d)["hidden_ott"].isna().all())
    def test_horizon_spaced_dates(self):
        d=pd.Series(pd.to_datetime(["2020-01-01","2020-02-01","2020-04-15","2020-04-15"]))
        self.assertEqual(nonoverlapping_dates(d,90).tolist(),[True,False,True,True])
    def test_stationary_null_not_breakout_proof(self):
        r=static_skill_null()
        self.assertEqual(r["true_growth"],0);self.assertGreater(r["auc_baseline_only"],.75)

if __name__=="__main__": unittest.main()
