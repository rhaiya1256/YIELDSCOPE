import sys
from pathlib import Path
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from compare_lagged_models_all_trades import make_lag_features  # noqa: E402


class LagFeatureTests(unittest.TestCase):
    def test_features_use_only_previous_observations(self):
        sample = pd.DataFrame({
            "trade_date": pd.to_datetime(["2026-01-01", "2026-01-02", "2026-01-03"]),
            "isin": ["TEST1", "TEST1", "TEST1"],
            "weighted_average_yield_pct": [8.0, 9.0, 10.0],
            "weighted_average_price_rs": [100.0, 99.0, 98.0],
            "total_trade_value_lakhs": [10.0, 20.0, 30.0],
        })
        result = make_lag_features(sample).sort_values("trade_date").reset_index(drop=True)
        self.assertTrue(pd.isna(result.loc[0, "previous_yield_pct"]))
        self.assertEqual(result.loc[1, "previous_yield_pct"], 8.0)
        self.assertEqual(result.loc[2, "previous_yield_pct"], 9.0)
        self.assertEqual(result.loc[2, "prior_5obs_mean_yield_pct"], 8.5)
        self.assertEqual(result.loc[2, "previous_price_rs"], 99.0)

    def test_lag_features_do_not_use_current_target(self):
        first = pd.DataFrame({
            "trade_date": pd.to_datetime(["2026-01-01", "2026-01-02"]),
            "isin": ["TEST2", "TEST2"],
            "weighted_average_yield_pct": [8.0, 9.0],
            "weighted_average_price_rs": [100.0, 99.0],
            "total_trade_value_lakhs": [10.0, 20.0],
        })
        changed = first.copy()
        changed.loc[1, "weighted_average_yield_pct"] = 15.0
        a = make_lag_features(first).sort_values("trade_date").reset_index(drop=True)
        b = make_lag_features(changed).sort_values("trade_date").reset_index(drop=True)
        # The predictors for the second observation depend on day 1 only.
        self.assertEqual(a.loc[1, "previous_yield_pct"], b.loc[1, "previous_yield_pct"])
        self.assertEqual(a.loc[1, "prior_5obs_mean_yield_pct"], b.loc[1, "prior_5obs_mean_yield_pct"])

    def test_isins_are_featured_independently(self):
        sample = pd.DataFrame({
            "trade_date": pd.to_datetime(["2026-01-01", "2026-01-02", "2026-01-01"]),
            "isin": ["A", "A", "B"],
            "weighted_average_yield_pct": [8.0, 9.0, 12.0],
            "weighted_average_price_rs": [100.0, 99.0, 95.0],
            "total_trade_value_lakhs": [10.0, 20.0, 5.0],
        })
        result = make_lag_features(sample)
        b = result[result["isin"] == "B"].iloc[0]
        self.assertTrue(pd.isna(b["previous_yield_pct"]))


if __name__ == "__main__":
    unittest.main()
