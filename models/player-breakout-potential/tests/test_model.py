import sys
import unittest
from pathlib import Path
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"implementation"))
from model import clean, assemble, metrics, mean, BASIC, EXTRA

def fixture():
    dates=["2017-07-03","2017-09-03","2017-10-15","2017-11-15","2017-12-15",
           "2018-01-07","2018-01-21","2018-07-01"]
    records=[]
    for p in (1,2):
        for i,t in enumerate(dates):
            gain=1 if i in (5,6) else 0
            records.append({"player id":p,"player":"Hypothetical","tournament id":i,"date":t,
                            "season":int(t[:4]),"n_rounds":4,"Finish":"T10" if gain else "T40",
                            "sg_ott":gain,"sg_app":0,"sg_arg":0,"sg_putt":0,
                            "sg_total":gain,"course":"C"})
    return pd.DataFrame(records)

class Tests(unittest.TestCase):
    def test_clean_name_collision_and_duplicate_quarantine(self):
        raw=fixture(); x,a=clean(pd.concat([raw,raw.iloc[[0]]]))
        self.assertEqual(a["duplicate_rows_quarantined"],2)
        self.assertEqual(len(x),15)
        self.assertEqual(x.player.nunique(),2)
    def test_sg_mismatch(self):
        raw=fixture();raw.loc[0,"sg_total"]=5
        x,a=clean(raw)
        self.assertEqual(a["sg_sum_mismatch"],1)
        self.assertEqual(len(x),15)
    def test_missing_is_not_zero(self):
        raw=fixture();raw.loc[0,"sg_ott"]=np.nan
        x,a=clean(raw)
        self.assertEqual(a["missing_sg"],1)
        self.assertEqual(len(x),15)
    def test_target_and_baseline(self):
        x,_=clean(fixture()); a=assemble(x)
        row=a[(a.player==1)&(a.date==pd.Timestamp("2018-01-01"))].iloc[0]
        self.assertEqual((row.base_sg,row.recent_sg,row.sg_30,row.finish_30),(0,0,1,1))
        self.assertTrue(pd.isna(row.sg_90)) # only two events, fewer than 3 required
    def test_no_future_feature_leakage(self):
        raw=fixture();x,_=clean(raw);old=assemble(x)
        mask=raw.date.isin(["2018-01-07","2018-01-21"])
        raw.loc[mask,["sg_total","sg_ott"]]=-2
        raw.loc[mask,"Finish"]="CUT"
        x,_=clean(raw);new=assemble(x)
        old=old[(old.date==pd.Timestamp("2018-01-01"))].reset_index(drop=True)
        new=new[(new.date==pd.Timestamp("2018-01-01"))].reset_index(drop=True)
        pd.testing.assert_frame_equal(old[BASIC+EXTRA],new[BASIC+EXTRA])
        self.assertEqual(new.sg_30.tolist(),[0,0])
    def test_left_censor_washout(self):
        raw=fixture();raw.loc[0,"season"]=2015
        x,_=clean(raw);a=assemble(x)
        self.assertNotIn(1,a.player.tolist())
    def test_right_censor_no_future_activity(self):
        raw=fixture();raw=raw[raw.date<"2018-01-20"]
        x,_=clean(raw);a=assemble(x)
        row=a[a.date==pd.Timestamp("2018-01-01")].iloc[0]
        self.assertTrue(pd.isna(row.sg_30))
    def test_unweighted_event_vs_round_weighted_sg(self):
        d=pd.DataFrame({"rounds":[2,4],"sg_total":[-1,2]})
        self.assertEqual(mean(d,"sg_total"),1)
    def test_metrics(self):
        m=metrics([0,1],[.2,.8])
        self.assertAlmostEqual(m["brier"],.04)
        self.assertEqual(m["auroc"],1)
        self.assertEqual(m["top_decile_lift"],2)
    def test_missing_required(self):
        with self.assertRaises(ValueError): clean(fixture().drop(columns="sg_ott"))
    def test_tie_hidden_gap(self):
        x,_=clean(fixture()); a=assemble(x)
        row=a[a.date==pd.Timestamp("2018-01-01")]
        self.assertEqual(row.elite_skill_gap.tolist(),[0,0])

if __name__=="__main__": unittest.main()
