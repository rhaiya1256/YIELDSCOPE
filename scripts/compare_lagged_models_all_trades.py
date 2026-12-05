"""Compare lagged-only YTM models on all CBM trade rows.

This is an exploratory next-step experiment. It deliberately avoids the
partially overlapping NTRP reference file so that the whole trade sample can
be used. Every feature for a row is computed only from earlier observations
for the same ISIN.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/processed/cbm_trades_clean.csv"
REPORTS = ROOT / "reports"
MODELS = ROOT / "models"
FEATURES = [
    "previous_yield_pct",
    "previous_price_rs",
    "previous_total_trade_value_lakhs",
    "days_since_previous_trade",
    "prior_observation_count",
    "prior_5obs_mean_yield_pct",
    "prior_5obs_std_yield_pct",
    "prior_5obs_mean_price_rs",
    "prior_5obs_mean_trade_value_lakhs",
]
TARGET = "weighted_average_yield_pct"


def make_lag_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values(["isin", "trade_date"]).copy()
    g = df.groupby("isin", sort=False)
    df["previous_trade_date"] = g["trade_date"].shift(1)
    df["previous_yield_pct"] = g[TARGET].shift(1)
    df["previous_price_rs"] = g["weighted_average_price_rs"].shift(1)
    df["previous_total_trade_value_lakhs"] = g["total_trade_value_lakhs"].shift(1)
    df["prior_observation_count"] = g.cumcount()
    df["days_since_previous_trade"] = (
        df["trade_date"] - df["previous_trade_date"]
    ).dt.days
    df["prior_5obs_mean_yield_pct"] = g[TARGET].transform(
        lambda s: s.shift(1).rolling(5, min_periods=1).mean()
    )
    df["prior_5obs_std_yield_pct"] = g[TARGET].transform(
        lambda s: s.shift(1).rolling(5, min_periods=2).std()
    )
    df["prior_5obs_mean_price_rs"] = g["weighted_average_price_rs"].transform(
        lambda s: s.shift(1).rolling(5, min_periods=1).mean()
    )
    df["prior_5obs_mean_trade_value_lakhs"] = g["total_trade_value_lakhs"].transform(
        lambda s: s.shift(1).rolling(5, min_periods=1).mean()
    )
    return df.sort_values(["trade_date", "isin"]).reset_index(drop=True)


def metric_row(y, pred):
    return {
        "mae_percentage_points": float(mean_absolute_error(y, pred)),
        "rmse_percentage_points": float(np.sqrt(mean_squared_error(y, pred))),
        "r2": float(r2_score(y, pred)),
    }


def conformal_summary(y_cal, p_cal, y_test, p_test, alpha=0.10):
    residuals = np.abs(np.asarray(y_cal) - np.asarray(p_cal))
    n = len(residuals)
    k = min(n, math.ceil((n + 1) * (1 - alpha)))
    q = float(np.sort(residuals)[k - 1])
    y_test = np.asarray(y_test)
    p_test = np.asarray(p_test)
    lo, hi = p_test - q, p_test + q
    return {
        "nominal_coverage": 1 - alpha,
        "calibration_rows": int(n),
        "absolute_error_quantile_percentage_points": q,
        "test_empirical_coverage": float(np.mean((y_test >= lo) & (y_test <= hi))),
        "test_mean_interval_width_percentage_points": float(2 * q),
    }, lo, hi


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    if not SOURCE.exists():
        raise FileNotFoundError(f"Missing prepared trade file: {SOURCE}")

    raw = pd.read_csv(SOURCE, parse_dates=["trade_date"])
    d = make_lag_features(raw)
    d = d.dropna(subset=[TARGET, "previous_yield_pct"]).copy()

    train = d[d.trade_date <= pd.Timestamp("2026-11-25")].copy()
    calibration = d[d.trade_date.isin(pd.to_datetime(["2026-11-26", "2026-11-27"]))].copy()
    test = d[d.trade_date >= pd.Timestamp("2026-11-30")].copy()
    if min(len(train), len(calibration), len(test)) == 0:
        raise ValueError("A chronological partition is empty")

    X_train, y_train = train[FEATURES], train[TARGET]
    X_cal, y_cal = calibration[FEATURES], calibration[TARGET]
    X_test, y_test = test[FEATURES], test[TARGET]

    models = {
        "ridge": make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=10.0)),
        "random_forest": make_pipeline(
            SimpleImputer(strategy="median"),
            RandomForestRegressor(
                n_estimators=400, min_samples_leaf=4, max_features=0.8,
                random_state=42, n_jobs=-1
            ),
        ),
        "hist_gradient_boosting": make_pipeline(
            SimpleImputer(strategy="median"),
            HistGradientBoostingRegressor(
                max_iter=250, learning_rate=0.05, max_leaf_nodes=15,
                l2_regularization=2.0, random_state=42
            ),
        ),
    }

    predictions = pd.DataFrame({
        "trade_date": test["trade_date"].dt.strftime("%Y-%m-%d").to_numpy(),
        "isin": test["isin"].to_numpy(),
        "actual_weighted_average_yield_pct": y_test.to_numpy(),
        "previous_yield_baseline_pct": X_test["previous_yield_pct"].to_numpy(),
    })

    results = {
        "experiment": "all-trade lagged-only YTM model comparison",
        "target": TARGET,
        "features": FEATURES,
        "split": {
            "train_through": "2026-11-25",
            "calibration_dates": ["2026-11-26", "2026-11-27"],
            "test_dates": ["2026-11-30", "2026-12-01"],
        },
        "row_counts": {
            "source_trade_rows": int(len(raw)),
            "rows_with_prior_history": int(len(d)),
            "train": int(len(train)),
            "calibration": int(len(calibration)),
            "test": int(len(test)),
        },
        "models": {},
        "cautions": [
            "Only 11 trading dates are available; results are exploratory.",
            "The target is observed weighted-average YTM on dates/instruments that traded, not the latent fair value of non-traded bonds.",
            "The experiment uses lagged CBM trade features only; it does not yet predict benchmark-relative credit spread.",
            "Time-series dependence and market regime changes mean standard split-conformal exchangeability assumptions may not hold.",
            "Do not interpret this experiment as production-grade valuation or as proof of performance on truly non-traded instruments.",
        ],
    }

    baseline_cal = X_cal["previous_yield_pct"].to_numpy()
    baseline_test = X_test["previous_yield_pct"].to_numpy()
    results["models"]["previous_yield_baseline"] = {
        "test_metrics": metric_row(y_test, baseline_test)
    }
    conf, lo, hi = conformal_summary(y_cal, baseline_cal, y_test, baseline_test)
    results["models"]["previous_yield_baseline"]["conformal_90"] = conf
    predictions["baseline_lower_90_pct"] = lo
    predictions["baseline_upper_90_pct"] = hi

    fitted_models = {}
    for name, model in models.items():
        model.fit(X_train, y_train)
        p_cal = model.predict(X_cal)
        p_test = model.predict(X_test)
        conf, lo, hi = conformal_summary(y_cal, p_cal, y_test, p_test)
        results["models"][name] = {
            "test_metrics": metric_row(y_test, p_test),
            "conformal_90": conf,
        }
        predictions[f"{name}_predicted_yield_pct"] = p_test
        predictions[f"{name}_lower_90_pct"] = lo
        predictions[f"{name}_upper_90_pct"] = hi
        fitted_models[name] = model

    # Save only as an exploratory candidate. It is not a production valuation model.
    joblib.dump(fitted_models["random_forest"], MODELS / "all_trade_random_forest_exploratory.joblib")
    rf_cal_residuals = np.abs(y_cal.to_numpy() - fitted_models["random_forest"].predict(X_cal))
    rf_k = min(len(rf_cal_residuals), math.ceil((len(rf_cal_residuals) + 1) * 0.90))
    rf_q = float(np.sort(rf_cal_residuals)[rf_k - 1])
    metadata = {
        "model_name": "random_forest_lagged_yield_exploratory",
        "model_version": "0.1.0-exploratory",
        "target": TARGET,
        "features": FEATURES,
        "training_cutoff": "2026-11-25",
        "calibration_dates": ["2026-11-26", "2026-11-27"],
        "nominal_interval_coverage": 0.90,
        "calibration_absolute_error_quantile_percentage_points": rf_q,
        "training_feature_ranges": {
            feature: {
                "min": float(pd.to_numeric(X_train[feature], errors="coerce").min()),
                "max": float(pd.to_numeric(X_train[feature], errors="coerce").max()),
            }
            for feature in FEATURES
        },
        "limitations": [
            "Predicts observed weighted-average YTM for traded bonds; not yet validated as fair value for non-traded bonds.",
            "Only 11 trading dates are available.",
            "Prediction interval is exploratory; serial dependence and market shifts may violate exchangeability assumptions.",
            "A simplified fixed-rate bullet-bond price is calculated downstream by the Java API; advanced bond conventions and historical benchmark-relative spread prediction are not yet implemented.",
        ],
    }
    (MODELS / "all_trade_model_metadata.json").write_text(json.dumps(metadata, indent=2))

    results["date_level_test_rows"] = {
        str(date.date()): int(count)
        for date, count in test.groupby("trade_date").size().items()
    }
    results["target_quality_flags"] = {
        "test_yield_below_1_or_above_25_pct": int(((y_test < 1) | (y_test > 25)).sum()),
        "all_rows_yield_below_1_or_above_25_pct": int(((raw[TARGET] < 1) | (raw[TARGET] > 25)).sum()),
        "policy": "Review flags are retained; the primary metrics include every eligible test observation.",
    }

    # Diagnose performance by observation gap. This is a recency proxy, not
    # a complete or authoritative market-liquidity measure.
    test_diag = test[["trade_date", "isin", "days_since_previous_trade", TARGET]].copy()
    test_diag["rf_abs_error"] = np.abs(y_test.to_numpy() - fitted_models["random_forest"].predict(X_test))
    test_diag["baseline_abs_error"] = np.abs(y_test.to_numpy() - baseline_test)
    test_diag["recency_group"] = pd.cut(
        test_diag["days_since_previous_trade"],
        bins=[0, 2, 5, np.inf],
        labels=["1-2 days", "3-5 days", "6+ days"],
    )
    recency = test_diag.groupby("recency_group", observed=True).agg(
        rows=("isin", "size"),
        mean_days_since_previous_trade=("days_since_previous_trade", "mean"),
        random_forest_mae=("rf_abs_error", "mean"),
        previous_yield_baseline_mae=("baseline_abs_error", "mean"),
    ).reset_index()
    results["test_recency_diagnostic"] = recency.to_dict(orient="records")

    # Sensitivity only: report metrics without flagged targets, but retain
    # flagged observations in the primary reported metrics.
    test_flag = (y_test.to_numpy() < 1) | (y_test.to_numpy() > 25)
    if (~test_flag).any():
        results["sensitivity_excluding_yield_review_flags"] = {
            "rows": int((~test_flag).sum()),
            "random_forest": metric_row(y_test.to_numpy()[~test_flag], fitted_models["random_forest"].predict(X_test)[~test_flag]),
            "previous_yield_baseline": metric_row(y_test.to_numpy()[~test_flag], baseline_test[~test_flag]),
            "note": "Sensitivity analysis only; flagged values remain in the primary results and require source-level review.",
        }

    predictions.to_csv(REPORTS / "all_trade_model_comparison_predictions.csv", index=False)
    (REPORTS / "all_trade_model_comparison.json").write_text(json.dumps(results, indent=2))

    lines = [
        "# YIELDSCOPE – All-trade lagged model comparison",
        "",
        "**Status: exploratory only.** This experiment uses every trade row with a prior observation, not only rows matched to the supplementary NTRP file.",
        "",
        f"- Source rows: {len(raw):,}",
        f"- Rows with prior history: {len(d):,}",
        f"- Train / calibration / test: {len(train):,} / {len(calibration):,} / {len(test):,}",
        "- Features: lagged CBM observations only; no NTRP metadata is used.",
        "",
        "| Model | MAE (yield pp) | RMSE (yield pp) | R² | 90% interval coverage | Mean interval width (pp) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, result in results["models"].items():
        m, c = result["test_metrics"], result["conformal_90"]
        lines.append(
            f"| {name} | {m['mae_percentage_points']:.4f} | {m['rmse_percentage_points']:.4f} | "
            f"{m['r2']:.4f} | {c['test_empirical_coverage']:.3f} | "
            f"{c['test_mean_interval_width_percentage_points']:.4f} |"
        )
    lines += ["", "## Test performance by time since the previous observation", "", "This is a recency diagnostic only; days since the previous reported trade is not a complete liquidity measure.", "", "| Gap group | Rows | Mean gap (days) | Random Forest MAE | Previous-yield MAE |", "|---|---:|---:|---:|---:|"]
    for row in results["test_recency_diagnostic"]:
        lines.append(
            f"| {row['recency_group']} | {row['rows']} | {row['mean_days_since_previous_trade']:.2f} | "
            f"{row['random_forest_mae']:.4f} | {row['previous_yield_baseline_mae']:.4f} |"
        )
    sens = results.get("sensitivity_excluding_yield_review_flags")
    if sens:
        lines += ["", "## Sensitivity analysis", "", f"Excluding {len(test) - sens['rows']} test rows flagged for yield review (only for this sensitivity check):", "", f"- Random Forest MAE: {sens['random_forest']['mae_percentage_points']:.4f} percentage points", f"- Previous-yield baseline MAE: {sens['previous_yield_baseline']['mae_percentage_points']:.4f} percentage points", "", "Flagged rows remain included in the primary reported metrics."]
    lines += ["", "## Limitations", *[f"- {c}" for c in results["cautions"]], ""]
    (REPORTS / "all_trade_model_comparison.md").write_text("\n".join(lines))

    print((REPORTS / "all_trade_model_comparison.md").read_text())


if __name__ == "__main__":
    main()
