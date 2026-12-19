"""Hand-calculated and leakage fixtures for research trajectory estimators."""
import unittest
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"implementation"))
from trajectory import fit_trajectory, disjoint_window_change, peer_midrank

def dates(days):
    cutoff=np.datetime64("2020-07-01")
    return [cutoff+np.timedelta64(d,"D") for d in days]

class Tests(unittest.TestCase):
    def test_exact_linear_calendar_units(self):
        r=fit_trajectory(dates([-90,-60,-30]),[-1,0,1],[4,4,4],"2020-07-01")
        self.assertAlmostEqual(r.slope,1.)
        self.assertAlmostEqual(r.current_level,2.)
        self.assertAlmostEqual(r.slope_se,0.)
        self.assertTrue(np.isnan(r.curvature))
        self.assertEqual(r.effective_n,3.)
    def test_quadratic_curvature(self):
        # y=(x+6)^2, x=-6..-1 monthly; second derivative exactly 2.
        r=fit_trajectory(dates([-180,-150,-120,-90,-60,-30]),[0,1,4,9,16,25],[4]*6,"2020-07-01")
        self.assertAlmostEqual(r.curvature,2.)
        self.assertAlmostEqual(r.curvature_se,0.)
    def test_disjoint_irregular_windows_and_shrinking(self):
        # Both windows variance of mean 1/3; tau²=.25 gives shrink=3/11.
        ds=dates([-180,-150,-120,-90,-75,-15])
        r=disjoint_window_change(ds,[0,1,2,1,2,3],[4]*6,"2020-07-01")
        self.assertEqual(r.prior_n_dates,3);self.assertEqual(r.recent_n_dates,3)
        self.assertAlmostEqual(r.prior_mean,1.)
        self.assertAlmostEqual(r.recent_mean,2.)
        self.assertAlmostEqual(r.change,1.)
        self.assertAlmostEqual(r.trend_per_30d,1/3)
        self.assertAlmostEqual(r.change_se,np.sqrt(2/3))
        self.assertAlmostEqual(r.shrunk_change,3/11)
    def test_at_or_after_cutoff_never_affects_features(self):
        d=dates([-180,-150,-120,-90,-60,-30])
        y=[0,1,2,3,4,5]; w=[4]*6
        base=fit_trajectory(d,y,w,"2020-07-01")
        new=fit_trajectory(d+dates([0,15]),y+[999,-999],w+[999,999],"2020-07-01")
        np.testing.assert_allclose(list(base.__dict__.values()),list(new.__dict__.values()),equal_nan=True)
        base=disjoint_window_change(d,y,w,"2020-07-01")
        new=disjoint_window_change(d+dates([0,15]),y+[999,-999],w+[999,999],"2020-07-01")
        np.testing.assert_allclose(list(base.__dict__.values()),list(new.__dict__.values()),equal_nan=True)
    def test_short_span_sparse_and_highly_unequal_weights(self):
        self.assertTrue(np.isnan(fit_trajectory(dates([-21,-14,-7]),[0,1,2],[4]*3,"2020-07-01").slope))
        self.assertTrue(np.isnan(fit_trajectory(dates([-100,-70,-40]),[0,1,2],[4,1,1],"2020-07-01").slope))
        self.assertTrue(np.isnan(disjoint_window_change(dates([-120,-80,-30]),[0,1,2],[4]*3,"2020-07-01").change))
    def test_same_date_not_extra_independent_sample(self):
        r=fit_trajectory(dates([-90,-90,-60,-30]),[0,0,1,2],[4]*4,"2020-07-01")
        self.assertEqual(r.n_dates,3)
        self.assertEqual(r.effective_n,3.)
        self.assertAlmostEqual(r.slope,1.)
    def test_peer_rank_endpoints_ties_and_missing(self):
        values=np.array([0]*2+list(range(1,24))+[np.nan])
        out=peer_midrank(values)
        self.assertAlmostEqual(out[0],.5/24)
        self.assertEqual(out[0],out[1])
        self.assertAlmostEqual(out[-2],1.)
        self.assertTrue(np.isnan(out[-1]))
        self.assertTrue(np.all(np.isnan(peer_midrank(range(24)))))
        np.testing.assert_allclose(peer_midrank([7]*25),.5)
    def test_reject_shape_and_invalid_cutoff(self):
        with self.assertRaises(ValueError):
            fit_trajectory(dates([-90,-60]),[1],[4,4],"2020-07-01")
        with self.assertRaises(ValueError):
            fit_trajectory(dates([-90,-60]),[1,2],[4,4],"NaT")
        with self.assertRaises(ValueError):
            disjoint_window_change(dates([-90,-60]),[1,2],[4,4],"2020-07-01",prior_scale=0.)

if __name__=="__main__":
    unittest.main()
