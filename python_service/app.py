"""YIELDSCOPE exploratory yield-inference service.

This service returns an estimated weighted-average YTM, not a fair bond price.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Optional

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models/all_trade_random_forest_exploratory.joblib"
METADATA_PATH = ROOT / "models/all_trade_model_metadata.json"

if not MODEL_PATH.exists() or not METADATA_PATH.exists():
    raise RuntimeError("Exploratory model artifacts are missing. Run the model comparison script first.")

MODEL = joblib.load(MODEL_PATH)
METADATA = json.loads(METADATA_PATH.read_text())
FEATURES = METADATA["features"]

app = FastAPI(
    title="YIELDSCOPE ML Inference API",
    version="0.1.0-exploratory",
    description=(
        "Exploratory YTM prediction from prior CBM trade observations. "
        "Not a production fair-value or investment-pricing service."
    ),
)


class YieldEstimateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    previous_yield_pct: float = Field(..., description="Previous observed weighted-average YTM, in percent")
    previous_price_rs: Optional[float] = None
    previous_total_trade_value_lakhs: Optional[float] = None
    days_since_previous_trade: Optional[float] = Field(None, ge=0)
    prior_observation_count: Optional[float] = Field(None, ge=0)
    prior_5obs_mean_yield_pct: Optional[float] = None
    prior_5obs_std_yield_pct: Optional[float] = Field(None, ge=0)
    prior_5obs_mean_price_rs: Optional[float] = None
    prior_5obs_mean_trade_value_lakhs: Optional[float] = None


class YieldEstimateResponse(BaseModel):
    model_version: str
    predicted_weighted_average_yield_pct: float
    exploratory_90_percent_interval_yield_pct: dict[str, float]
    input_outside_training_feature_range: bool
    out_of_range_features: list[str]
    status: str
    warning: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "UP", "model_version": METADATA["model_version"]}


@app.post("/api/v1/yield-estimates", response_model=YieldEstimateResponse)
def estimate_yield(request: YieldEstimateRequest) -> YieldEstimateResponse:
    payload = request.model_dump()
    row = {feature: payload.get(feature) for feature in FEATURES}
    frame = pd.DataFrame([row])

    for feature in FEATURES:
        value = frame[feature].iloc[0]
        if value is not None and not pd.isna(value) and not math.isfinite(float(value)):
            raise HTTPException(status_code=422, detail=f"{feature} must be finite")

    prediction = float(MODEL.predict(frame[FEATURES])[0])
    q = float(METADATA["calibration_absolute_error_quantile_percentage_points"])

    out_of_range: list[str] = []
    for feature in FEATURES:
        value = frame[feature].iloc[0]
        if value is None or pd.isna(value):
            continue
        bounds = METADATA["training_feature_ranges"][feature]
        if float(value) < bounds["min"] or float(value) > bounds["max"]:
            out_of_range.append(feature)

    return YieldEstimateResponse(
        model_version=METADATA["model_version"],
        predicted_weighted_average_yield_pct=round(prediction, 4),
        exploratory_90_percent_interval_yield_pct={
            "lower": round(prediction - q, 4),
            "upper": round(prediction + q, 4),
        },
        input_outside_training_feature_range=bool(out_of_range),
        out_of_range_features=out_of_range,
        status="OUTSIDE_TRAINING_RANGE" if out_of_range else "EXPLORATORY_ONLY",
        warning=(
            "This model predicts observed weighted-average YTM for traded bonds with prior trade history. "
            "It is not yet validated as fair-value pricing for non-traded bonds. The interval is exploratory, "
            "not a production guarantee under market shifts."
        ),
    )
