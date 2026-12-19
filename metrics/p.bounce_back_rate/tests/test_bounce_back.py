import copy
import sqlite3
import sys
import unittest
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / p) for p in ("implementation", "examples")]
from bounce_back import calculate, FIELDS
from generate_fixture import fixture


def run(rows):
    return calculate(rows, 2026, "2026-12-19")


class TestBounceBack(unittest.TestCase):
    def setUp(self):
        self.rows = list(fixture())

    def test_expected_cohort(self):
        r = run(self.rows)
        self.assertEqual(r["rating_cohort_size"], 4)
        a, b, c, d, e = r["players"]
        self.assertEqual([p["bounce_back_pct"] for p in (a,b,c,d,e)], [100,50,50,0,None])
        self.assertEqual([p["bounce_back_rating"] for p in (a,b,c,d,e)], [100,50,50,0,None])
        self.assertEqual((a["completed_rounds"],a["opportunities"],a["successes"]), (20,40,40))

    def test_order_invariance(self):
        self.assertEqual(run(self.rows), run(reversed(self.rows)))

    def test_incomplete_round_excluded(self):
        r = run(self.rows[1:])["players"][0]
        self.assertEqual((r["completed_rounds"], r["excluded_rounds"], r["bounce_back_pct"]), (19,1,None))

    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):
            run(self.rows + [self.rows[0]])

    def test_nonsequence_rejected(self):
        rows = copy.deepcopy(self.rows)
        rows[0]["hole_number"] = 18
        with self.assertRaises(ValueError):
            run(rows)

    def test_bad_score_rejected(self):
        rows = copy.deepcopy(self.rows)
        rows[0]["strokes"] = 0
        with self.assertRaises(ValueError):
            run(rows)

    def test_as_of_and_tour_filter(self):
        self.assertEqual(calculate(self.rows, 2026, "2025-12-31")["players"], [])
        self.assertEqual(calculate(self.rows, 2026, "2026-12-19", "OTHER")["players"], [])

    def test_zero_opportunities(self):
        rows = [dict(r, strokes=4) for r in self.rows if r["player_id"]=="A"]
        p = run(rows)["players"][0]
        self.assertEqual((p["opportunities"], p["bounce_back_pct"], p["bounce_back_rating"]), (0,None,None))

    def test_single_player_rating_null(self):
        p = run([r for r in self.rows if r["player_id"]=="A"])["players"][0]
        self.assertEqual(p["bounce_back_pct"], 100)
        self.assertIsNone(p["bounce_back_rating"])

    def test_sparse_rating_denominator(self):
        rows = [dict(r, strokes=4) if r["player_id"]=="A" and
                r["round_number"] != 1 else r for r in self.rows]
        p = run(rows)["players"][0]
        self.assertEqual((p["opportunities"],p["bounce_back_pct"],p["bounce_back_rating"]), (10,100,None))

    def test_actual_play_order_crosses_numbering_boundary(self):
        # Starting on 10: actual hole 18 is position 9 and hole 1 position 10.
        # The final actual hole 9 must not feed into the first hole 10.
        rows = [dict(r, strokes=4) for r in self.rows if r["player_id"]=="A"]
        for row in rows:
            if row["hole_number"] == 18:
                row["strokes"] = 5
            if row["hole_number"] == 1:
                row["strokes"] = 3
            if row["play_order"] == 18:
                row["strokes"] = 5
        p = run(rows)["players"][0]
        self.assertEqual((p["opportunities"], p["successes"]), (10,10))
        # Physical hole-number order would miss all 18 -> 1 recoveries.
        naive = 0
        for j in range(0,len(rows),18):
            scores = sorted(rows[j:j+18], key=lambda r:r["hole_number"])
            naive += sum(a["strokes"]>a["par"] and b["strokes"]<b["par"]
                         for a,b in zip(scores,scores[1:]))
        self.assertEqual(naive, 0)

    def test_fractional_input_rejected(self):
        rows = copy.deepcopy(self.rows)
        rows[0]["strokes"] = 4.7
        with self.assertRaises(ValueError):
            run(rows)

    def test_round_status_incomplete(self):
        rows = [dict(r, round_status="incomplete") if r["player_id"]=="A" and r["event_id"]=="F1"
                and r["round_number"]==1 else r for r in self.rows]
        p = run(rows)["players"][0]
        self.assertEqual((p["completed_rounds"],p["excluded_rounds"]), (19,1))

    def test_all_tied(self):
        rows = [dict(r, strokes=5 if r["play_order"] in (1,4) else 3 if r["play_order"]==2 else 4)
                for r in self.rows]
        self.assertEqual([p["bounce_back_rating"] for p in run(rows)["players"]], [50,50,50,50,None])

    def test_independent_sql_reconciliation(self):
        con = sqlite3.connect(":memory:")
        con.execute("CREATE TABLE holes(tour,season,event_id,player_id,round_number,round_date,play_order,hole_number,par,strokes,round_status)")
        con.executemany("INSERT INTO holes VALUES (?,?,?,?,?,?,?,?,?,?,?)", ([r[k] for k in FIELDS] for r in self.rows))
        actual = con.execute("""
            WITH pairs AS (
              SELECT player_id, strokes-par AS delta,
                LEAD(strokes-par) OVER (
                  PARTITION BY player_id,event_id,round_number ORDER BY play_order
                ) AS next_delta FROM holes
            )
            SELECT player_id, COUNT(*), SUM(CASE WHEN next_delta<0 THEN 1 ELSE 0 END)
            FROM pairs WHERE delta>0 AND next_delta IS NOT NULL GROUP BY player_id ORDER BY player_id
        """).fetchall()
        expected = [(p["player_id"],p["opportunities"],p["successes"]) for p in run(self.rows)["players"]]
        self.assertEqual(actual, expected)
        con.close()


if __name__ == "__main__":
    unittest.main()
