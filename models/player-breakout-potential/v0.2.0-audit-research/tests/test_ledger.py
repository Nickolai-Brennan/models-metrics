import pathlib
import sys
import unittest

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "implementation"))
from ledger import build_ledger  # noqa: E402


def row(player="A", event="1", **updates):
    record = {"player id": player, "tournament id": event, "date": "2020-01-05",
              "season": "2020", "n_rounds": "4", "course": "Course",
              "Finish": "T12", "sg_total": "1.0",
              "sg_ott": "0.2", "sg_app": "0.5", "sg_arg": "0.1", "sg_putt": "0.2"}
    record.update(updates)
    return record


class TestLedger(unittest.TestCase):
    def test_independent_targets_and_numeric_strings(self):
        frame = pd.DataFrame([
            row("a", "1", sg_app="bad"),
            row("b", "2", Finish="WD"),
            row("c", "3", sg_total=np.inf),
            row("d", "4", n_rounds="1", Finish="WD"),
        ])
        d, a = build_ledger(frame)
        self.assertEqual(d.start_valid.tolist(), [True]*4)
        self.assertEqual(d.sg_valid.tolist(), [True, True, False, False])
        self.assertEqual(d.components_valid.tolist(), [False, True, False, False])
        self.assertEqual(d.finish_valid.tolist(), [True, False, True, False])
        self.assertEqual(d.loc[0, "sg_total"], 1.0)
        self.assertTrue(pd.isna(d.loc[1, "top25"]))
        self.assertEqual(a["sg_without_complete_components_rows"], 1)
        self.assertEqual(a["finish_without_sg_rows"], 1)
        self.assertEqual(a["sg_without_finish_rows"], 1)

    def test_duplicate_conflict_and_identical_copy(self):
        original = row("a", "1")
        conflict = row("b", "2")
        d, a = build_ledger(pd.DataFrame([
            original, dict(original), conflict, {**conflict, "sg_total": "2.0"}
        ]))
        self.assertEqual(d.player.tolist(), ["a"])
        self.assertEqual(a["exact_duplicate_copies_collapsed"], 1)
        self.assertEqual(a["conflicting_player_event_rows"], 2)
        self.assertEqual(a["conflicting_player_event_keys"], 1)

    def test_invalid_keys_and_rounds_and_ranks(self):
        records = [
            row("a", "1", season=2020.3),
            row("b", "2", n_rounds=2.5, Finish="12"),
            row("c", "3", Finish="T12.5"),
            row("d", "4", Finish="CUT"),
            row("e", "5", Finish="MDF"),
            row("f", "6", Finish="inf"),
            row("", "7"),
            row("g", "8", date="not a date"),
        ]
        d, a = build_ledger(pd.DataFrame(records))
        self.assertEqual(d.player.tolist(), ["b","c","d","e","f"])
        self.assertEqual(a["invalid_key_date_season_rows"], 3)
        self.assertEqual(d.start_valid.tolist(), [False, True, True, True, True])
        self.assertEqual(d.finish_valid.tolist(), [False, False, True, True, False])
        self.assertEqual(d.loc[2, "top25"], 0.0)

    def test_component_sum_no_effect_on_total_or_finish(self):
        d, _ = build_ledger(pd.DataFrame([row(sg_app="9")]))
        self.assertTrue(d.sg_valid.iloc[0])
        self.assertFalse(d.components_valid.iloc[0])
        self.assertTrue(d.finish_valid.iloc[0])

    def test_event_date_disagreement_quarantined(self):
        d, a = build_ledger(pd.DataFrame([
            row("a","X"),
            row("b","X", date="2020-01-06"),
            row("a","Y")
        ]))
        self.assertEqual(d.event.tolist(), ["Y"])
        self.assertEqual(a["conflicting_event_date_rows"], 2)

    def test_no_future_derived_career_stage(self):
        before = pd.DataFrame([row("a","X")])
        after = pd.concat([before, pd.DataFrame([
            row("a","Y", date="2021-01-03", season="2021")
        ])], ignore_index=True)
        early, _ = build_ledger(before)
        both, _ = build_ledger(after)
        pd.testing.assert_frame_equal(early, both.loc[both.date < "2021-01-01"].reset_index(drop=True))

    def test_empty_and_missing_columns(self):
        frame = pd.DataFrame([row()]).iloc[0:0]
        d, a = build_ledger(frame)
        self.assertTrue(d.empty)
        self.assertIsNone(a["coverage_of_observed_starts"]["sg"])
        with self.assertRaises(ValueError):
            build_ledger(pd.DataFrame([{"player id": "a"}]))


if __name__ == "__main__":
    unittest.main()
