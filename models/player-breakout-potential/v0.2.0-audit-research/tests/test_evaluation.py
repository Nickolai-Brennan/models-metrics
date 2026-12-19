import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "implementation"))
from evaluation import metrics, datewise_topk_lift, calibration_bins, paired_cluster_bootstrap_brier, chronological_purged_split


class EvaluationTests(unittest.TestCase):
    def test_fractional_boundary_tie_and_permutation(self):
        # Select two: a clear winner plus one of the three equal-score rows.
        y = np.array([1, 1, 0, 0])
        p = np.array([.9, .5, .5, .5])
        dates = np.array(["2020-01-01"] * 4)
        r = datewise_topk_lift(y, p, dates, fraction=.5, min_date_size=1)
        self.assertAlmostEqual(r["expected_nominated_positives"], 4/3)
        self.assertAlmostEqual(r["random_expected_positives"], 1)
        self.assertAlmostEqual(r["precision"], 2/3)
        self.assertAlmostEqual(r["lift"], 4/3)
        self.assertEqual(r["by_date"][0]["tie_count"], 3)
        self.assertAlmostEqual(r["by_date"][0]["tie_share"], 1/3)
        order = [2, 0, 3, 1]
        self.assertEqual(r, datewise_topk_lift(y[order], p[order], dates[order],
                                              fraction=.5, min_date_size=1))

    def test_aggregate_date_random_denominator_and_small_dates(self):
        # Jan 2 rows, k=1, random positive 1/2; Feb 4 rows, k=2, random positive 1.
        y = [1, 0, 1, 0, 1, 0, 1]
        p = [.8, .1, .7, .5, .6, .4, .9]
        dates = ["2020-01-01"]*2+["2020-02-01"]*4+["2020-03-01"]
        r = datewise_topk_lift(y,p,dates,fraction=.5,min_date_size=2)
        self.assertEqual((r["eligible_rows"],r["skipped_rows"],r["eligible_dates"],r["skipped_dates"]), (6,1,2,1))
        self.assertEqual(r["nominated_count"],3)
        self.assertEqual(r["expected_nominated_positives"],3)
        self.assertAlmostEqual(r["random_expected_positives"],1.5)
        self.assertAlmostEqual(r["lift"],2)
        sparse = datewise_topk_lift(y,p,dates,min_date_size=5)
        self.assertIsNone(sparse["lift"])
        self.assertEqual(sparse["skipped_rows"],7)

    def test_constant_scores_lift_is_one_even_if_prevalence_varies(self):
        y = [1, 0, 0, 0, 1, 1, 1, 1]
        p = [.4]*8
        d = ["2020-01-01"]*4+["2020-02-01"]*4
        r = datewise_topk_lift(y,p,d,fraction=.25,min_date_size=1)
        self.assertAlmostEqual(r["lift"],1)
        self.assertIsNone(datewise_topk_lift([0,0],[.1,.2],d[:2],min_date_size=1)["lift"])

    def test_proper_scores_and_calibration_edges(self):
        r = metrics([0,1],[.2,.8],["2020-01-01"]*2,min_date_size=1,bins=2)
        self.assertAlmostEqual(r["brier"],.04)
        self.assertAlmostEqual(r["log_loss"],-np.log(.8))
        self.assertEqual((r["auroc"],r["average_precision"]), (1,1))
        self.assertEqual([x["n"] for x in r["calibration"]],[1,1])
        self.assertAlmostEqual(r["ece"],.2)
        e = calibration_bins([0,1],[0,1],bins=4)
        self.assertEqual([x["n"] for x in e["bins"]],[1,0,0,1])
        self.assertEqual(e["ece"],0)
        z = metrics([0,0],[0,0],["2020-01-01"]*2,min_date_size=1)
        self.assertIsNone(z["auroc"])
        self.assertIsNone(z["average_precision"])

    def test_cluster_bootstrap_exact_constant_difference(self):
        # Every paired loss difference is -0.25; all resamples have same difference.
        y = [0, 1, 1, 0]
        candidate = [0,1,1,0]
        baseline = [.5]*4
        players = ["A","A","B","C"]
        r = paired_cluster_bootstrap_brier(y,candidate,baseline,players,n_boot=100)
        self.assertEqual(r["clusters"],3)
        self.assertAlmostEqual(r["difference"],-.25)
        self.assertAlmostEqual(r["ci_low"],-.25)
        self.assertAlmostEqual(r["ci_high"],-.25)
        self.assertEqual(r,paired_cluster_bootstrap_brier(y,candidate,baseline,players,n_boot=100))
        self.assertIsNone(paired_cluster_bootstrap_brier([0],[0],[.5],["A"])["ci_low"])

    def test_cluster_bootstrap_pairing_and_reproducibility(self):
        y = [0, 0, 1, 1]
        candidate = [0,.5,.6,.8]
        baseline = [.4,.4,.4,.4]
        ids = [2,2,1,1]
        a = paired_cluster_bootstrap_brier(y,candidate,baseline,ids,n_boot=100,seed=11)
        b = paired_cluster_bootstrap_brier(y,candidate,baseline,ids,n_boot=100,seed=11)
        self.assertEqual(a,b)
        self.assertAlmostEqual(a["difference"], np.mean((np.array(candidate)-y)**2-(np.array(baseline)-y)**2))
        self.assertLessEqual(a["ci_low"],a["ci_high"])

    def test_purged_split_boundary_and_archive_end(self):
        r = chronological_purged_split(
            ["2018-12-02","2018-12-03","2019-01-01","2020-12-02",
             "2020-12-03","2021-01-01","2021-02-01"],30,
             archive_end_exclusive="2021-03-03")
        self.assertEqual(np.flatnonzero(r["train"]).tolist(),[0])
        self.assertEqual(np.flatnonzero(r["validation"]).tolist(),[2,3])
        self.assertEqual(np.flatnonzero(r["purged"]).tolist(),[1,4])
        self.assertEqual(np.flatnonzero(r["test"]).tolist(),[5,6])
        # Feb 1 plus 30 days = Mar 3; exactly equal to exclusive boundary is allowed.
        e = chronological_purged_split(["2021-02-02"],30,archive_end_exclusive="2021-03-03")
        self.assertTrue(e["right_censored"][0])
        self.assertFalse(e["test"][0])
        self.assertTrue(np.all(sum(r.values())==1))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError): metrics([0],[1.1],["2020-01-01"])
        with self.assertRaises(ValueError): metrics([2],[.2],["2020-01-01"])
        with self.assertRaises(ValueError): metrics([0],[.2],[])
        with self.assertRaises(ValueError): chronological_purged_split(["2020-01-01"],0)
        with self.assertRaises(ValueError): paired_cluster_bootstrap_brier([0],[.2],[.3],[None])


if __name__ == "__main__":
    unittest.main()
