# YIELDSCOPE – Initial model experiment

**Status: exploratory only.** The current dataset contains 11 trading dates.

- Train rows: 837
- Calibration rows: 321
- Test rows: 338

## Random Forest
- MAE: 0.2455 percentage points
- RMSE: 0.4131 percentage points
- R²: 0.9560

## Previous-yield baseline
- MAE: 0.2342 percentage points
- RMSE: 0.4549 percentage points
- R²: 0.9466

## 90% split-conformal interval
- Calibration absolute-error quantile: 0.5011 percentage points
- Empirical test coverage: 0.891
- Mean interval width: 1.0022 percentage points

## Cautions
This is a short-window prototype, not evidence of production-grade performance. The target is observed weighted-average YTM because date-aligned historical government curves are not yet available. The test results should be extended with longer historical data before making generalisation or real-market accuracy claims.
