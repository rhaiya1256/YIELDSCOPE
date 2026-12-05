"""Exploratory chronological baseline for YIELDSCOPE.

Target: observed weighted-average YTM on trade date.
All predictors are prior observations or static reference fields.
This is a prototype experiment, not a production valuation claim.
"""
from __future__ import annotations
import json
from pathlib import Path
import math
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed/model_candidate_rows.csv"
OUT = ROOT / "models"
REPORT = ROOT / "reports"

NUMERIC = [
    "previous_yield_pct",
    "previous_price_rs",
    "previous_total_trade_value_lakhs",
    "prior_observation_count",
    "days_since_previous_trade",
    "prior_5obs_mean_yield_pct",
    "prior_5obs_std_yield_pct",
    "prior_5obs_mean_price_rs",
    "prior_5obs_mean_trade_value_lakhs",
    "coupon_rate_ntrp_pct",
    "remaining_maturity_years_ntrp",
    "face_value_ntrp_rs",
]
CATEGORICAL = [
    "instrument_type_ntrp",
    "coupon_frequency_ntrp",
    "day_count_convention_ntrp",
    "listing_status_ntrp",
]
TARGET = "target_weighted_average_yield_pct"


def metrics(y_true, y_pred):
    return {
        "mae_percentage_points": float(mean_absolute_error(y_true, y_pred)),
        "rmse_percentage_points": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "r2": float(r2_score(y_true, y_pred)),
    }


def main():
    if not DATA.exists():
        raise FileNotFoundError(f"Run prepare_dataset.py first: {DATA}")
    OUT.mkdir(parents=True, exist_ok=True)
    REPORT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(DATA, parse_dates=["trade_date"])
    df = df.dropna(subset=[TARGET, "previous_yield_pct"]).copy()

    train = df[df.trade_date <= pd.Timestamp("2026-11-25")].copy()
    calibration = df[df.trade_date.isin(pd.to_datetime(["2026-11-26", "2026-11-27"]))].copy()
    test = df[df.trade_date >= pd.Timestamp("2026-11-30")].copy()
    if min(len(train), len(calibration), len(test)) == 0:
        raise ValueError("Chronological train/calibration/test split produced an empty partition")

    numeric_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median", add_indicator=True)),
    ])
    categorical_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    preprocessor = ColumnTransformer([
        ("num", numeric_pipe, NUMERIC),
        ("cat", categorical_pipe, CATEGORICAL),
    ])
    pipeline = Pipeline([
        ("preprocess", preprocessor),
        ("model", RandomForestRegressor(
            n_estimators=300,
            min_samples_leaf=3,
            max_features=0.8,
            random_state=42,
            n_jobs=-1,
        )),
    ])

    pipeline.fit(train[NUMERIC + CATEGORICAL], train[TARGET])
    cal_pred = pipeline.predict(calibration[NUMERIC + CATEGORICAL])
    test_pred = pipeline.predict(test[NUMERIC + CATEGORICAL])

    # Persistence baseline: carry forward the last observed yield.
    cal_naive = calibration["previous_yield_pct"].to_numpy()
    test_naive = test["previous_yield_pct"].to_numpy()
    cal_residuals = np.abs(calibration[TARGET].to_numpy() - cal_pred)
    n_cal = len(cal_residuals)
    alpha = 0.10
    k = math.ceil((n_cal + 1) * (1 - alpha))
    q = float(np.sort(cal_residuals)[min(k, n_cal) - 1])

    y_test = test[TARGET].to_numpy()
    model_report = metrics(y_test, test_pred)
    baseline_report = metrics(y_test, test_naive)
    interval_low = test_pred - q
    interval_high = test_pred + q
    coverage = float(np.mean((y_test >= interval_low) & (y_test <= interval_high)))

    metrics_doc = {
        "experiment": "chronological exploratory YTM regression",
        "target": TARGET,
        "features_numeric": NUMERIC,
        "features_categorical": CATEGORICAL,
        "date_split": {
            "train": "through 2026-11-25",
            "calibration": ["2026-11-26", "2026-11-27"],
            "test": ["2026-11-30", "2026-12-01"],
        },
        "rows": {"train": int(len(train)), "calibration": int(len(calibration)), "test": int(len(test))},
        "random_forest": model_report,
        "previous_yield_baseline": baseline_report,
        "conformal": {
            "nominal_coverage": 0.90,
            "calibration_abs_error_quantile": q,
            "test_empirical_coverage": coverage,
            "test_mean_interval_width_percentage_points": float(2 * q),
        },
        "limitations": [
            "Only 11 trading dates are available; this is an exploratory prototype.",
            "Labels exist only on dates/instruments with reported trades, not on all illiquid instruments.",
            "The NTRP reference report is a supplementary source and has only partial ISIN overlap.",
            "The historical benchmark curve is not available for each trade date, so this experiment predicts YTM, not benchmark-relative credit spread.",
            "The split conformal interval is empirically evaluated on a small, time-ordered sample; market non-stationarity can invalidate exchangeability assumptions.",
        ],
    }
    (REPORT / "initial_model_metrics.json").write_text(json.dumps(metrics_doc, indent=2))
    (REPORT / "initial_model_report.md").write_text(
        "# YIELDSCOPE – Initial model experiment\n\n"
        "**Status: exploratory only.** The current dataset contains 11 trading dates.\n\n"
        f"- Train rows: {len(train)}\n- Calibration rows: {len(calibration)}\n- Test rows: {len(test)}\n\n"
        f"## Random Forest\n- MAE: {model_report['mae_percentage_points']:.4f} percentage points\n"
        f"- RMSE: {model_report['rmse_percentage_points']:.4f} percentage points\n"
        f"- R²: {model_report['r2']:.4f}\n\n"
        f"## Previous-yield baseline\n- MAE: {baseline_report['mae_percentage_points']:.4f} percentage points\n"
        f"- RMSE: {baseline_report['rmse_percentage_points']:.4f} percentage points\n"
        f"- R²: {baseline_report['r2']:.4f}\n\n"
        f"## 90% split-conformal interval\n- Calibration absolute-error quantile: {q:.4f} percentage points\n"
        f"- Empirical test coverage: {coverage:.3f}\n"
        f"- Mean interval width: {2*q:.4f} percentage points\n\n"
        "## Cautions\n"
        "This is a short-window prototype, not evidence of production-grade performance. The target is observed weighted-average YTM because date-aligned historical government curves are not yet available. The test results should be extended with longer historical data before making generalisation or real-market accuracy claims.\n"
    )

    pred = test[["trade_date", "isin", TARGET]].copy()
    pred["random_forest_predicted_yield_pct"] = test_pred
    pred["previous_yield_baseline_pct"] = test_naive
    pred["conformal_lower_90_pct"] = interval_low
    pred["conformal_upper_90_pct"] = interval_high
    pred.to_csv(REPORT / "initial_test_predictions.csv", index=False)
    joblib.dump(pipeline, OUT / "initial_yield_random_forest.joblib")
    print(json.dumps(metrics_doc, indent=2))


if __name__ == "__main__":
    main()
