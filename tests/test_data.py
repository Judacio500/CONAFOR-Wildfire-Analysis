import unittest

import pandas as pd

from evaluate import CLASSES, DATA, FEATURES, describe_prediction, load_data


class DataTests(unittest.TestCase):
    def test_original_snapshot(self):
        data = load_data(DATA)
        self.assertEqual(len(data), 56098)
        self.assertEqual((data["Fecha Inicio"].dt.year < 2024).sum(), 50727)
        self.assertEqual((data["Fecha Inicio"].dt.year == 2024).sum(), 5371)
        self.assertEqual(set(data["Causa"]), set(CLASSES))
        self.assertFalse(data[FEATURES].isna().any().any())
        self.assertTrue((data["lli"] == data["Longitud"] * data["Latitud"]).all())

    def test_reduced_snapshot_matches_full(self):
        reduced = pd.read_csv(DATA)
        full = pd.read_csv(DATA.with_name("R.csv.gz"))
        pd.testing.assert_frame_equal(reduced, full[reduced.columns])

    def test_metrics_perfect_prediction(self):
        scores = describe_prediction(list(CLASSES), list(CLASSES))
        self.assertEqual(scores["accuracy"], 1)
        self.assertEqual(scores["macro_f1"], 1)
        self.assertEqual(scores["samples"], 6)


if __name__ == "__main__":
    unittest.main()
