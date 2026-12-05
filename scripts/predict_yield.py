"""Run an exploratory YTM prediction from prior trade-history features.

This predicts observed weighted-average YTM, not fair price. The prediction
interval is an exploratory split-conformal interval from the current short
sample and must not be treated as a production guarantee.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models/all_trade_random_forest_exploratory.joblib"
METADATA_PATH = ROOT / "models/all_trade_model_metadata.json"


def predict(payload: dict[str, Any]) -> dict[str, Any]:
    if not MODEL_PATH.exists() or not METADATA_PATH.exists():
        raise FileNotFoundError("Model files are missing. Run scripts/compare_lagged_models_all_trades.py first.")
    metadata = json.loads(METADATA_PATH.read_text())
    features = metadata["features"]
    missing = [name for name in features if name not in payload]
    if missing:
        raise ValueError(f"Missing required feature(s): {', '.join(missing)}")

    row = {name: payload[name] for name in features}
    frame = pd.DataFrame([row])
    for name in features:
        frame[name] = pd.to_numeric(frame[name], errors="coerce")
    if pd.isna(frame["previous_yield_pct"].iloc[0]):
        raise ValueError("previous_yield_pct is required; this model needs prior trade history.")

    model = joblib.load(MODEL_PATH)
    estimate = float(model.predict(frame[features])[0])
    q = float(metadata["calibration_absolute_error_quantile_percentage_points"])

    out_of_range = []
    for name in features:
        value = frame[name].iloc[0]
        if pd.isna(value):
            continue
        bounds = metadata["training_feature_ranges"][name]
        if value < bounds["min"] or value > bounds["max"]:
            out_of_range.append(name)

    return {
        "model_version": metadata["model_version"],
        "predicted_weighted_average_yield_pct": round(estimate, 4),
        "exploratory_90_percent_interval_yield_pct": {
            "lower": round(estimate - q, 4),
            "upper": round(estimate + q, 4),
        },
        "input_outside_training_feature_range": bool(out_of_range),
        "out_of_range_features": out_of_range,
        "status": "EXPLORATORY_ONLY",
        "warning": (
            "This model predicts observed yields for bonds with prior trade history. "
            "It is not yet validated as fair-value pricing for non-traded bonds. "
            "The interval is not a production guarantee under changing market conditions."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="JSON file containing model features")
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text())
        print(json.dumps(predict(payload), indent=2))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
