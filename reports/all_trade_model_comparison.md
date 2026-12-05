# YIELDSCOPE – All-trade lagged model comparison

**Status: exploratory only.** This experiment uses every trade row with a prior observation, not only rows matched to the supplementary NTRP file.

- Source rows: 8,442
- Rows with prior history: 6,380
- Train / calibration / test: 3,656 / 1,318 / 1,406
- Features: lagged CBM observations only; no NTRP metadata is used.

| Model | MAE (yield pp) | RMSE (yield pp) | R² | 90% interval coverage | Mean interval width (pp) |
|---|---:|---:|---:|---:|---:|
| previous_yield_baseline | 0.3331 | 1.2930 | 0.6648 | 0.894 | 1.5714 |
| ridge | 0.3223 | 1.2515 | 0.6860 | 0.900 | 1.3903 |
| random_forest | 0.3088 | 0.6612 | 0.9124 | 0.900 | 1.4132 |
| hist_gradient_boosting | 0.3355 | 0.6945 | 0.9033 | 0.891 | 1.5157 |

## Test performance by time since the previous observation

This is a recency diagnostic only; days since the previous reported trade is not a complete liquidity measure.

| Gap group | Rows | Mean gap (days) | Random Forest MAE | Previous-yield MAE |
|---|---:|---:|---:|---:|
| 1-2 days | 563 | 1.00 | 0.2956 | 0.3097 |
| 3-5 days | 714 | 3.37 | 0.3221 | 0.3630 |
| 6+ days | 129 | 9.56 | 0.2927 | 0.2702 |

## Sensitivity analysis

Excluding 9 test rows flagged for yield review (only for this sensitivity check):

- Random Forest MAE: 0.2964 percentage points
- Previous-yield baseline MAE: 0.3318 percentage points

Flagged rows remain included in the primary reported metrics.

## Limitations
- Only 11 trading dates are available; results are exploratory.
- The target is observed weighted-average YTM on dates/instruments that traded, not the latent fair value of non-traded bonds.
- The experiment uses lagged CBM trade features only; it does not yet predict benchmark-relative credit spread.
- Time-series dependence and market regime changes mean standard split-conformal exchangeability assumptions may not hold.
- Do not interpret this experiment as production-grade valuation or as proof of performance on truly non-traded instruments.
