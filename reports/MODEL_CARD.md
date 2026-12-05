# Model card – YIELDSCOPE exploratory YTM model

## Intended purpose
Estimate the next observed weighted-average yield (YTM) for an ISIN that has a previous CBM trade observation in the supplied data window. This is a prototype for investigating lagged-yield prediction. It is **not yet validated as fair-value estimation for non-traded instruments**.

## Data
- 8,442 CBM trade observations across 11 dates (16-Nov-2026 through 01-Dec-2026).
- 6,380 observations have a prior observation for the same ISIN.
- Model training: through 25-Nov-2026; calibration: 26–27-Nov-2026; test: 30-Nov and 01-Dec-2026.
- The supplementary NTRP report and 04-Dec RetailBonds curve are not used as model inputs.

## Target
Same-day weighted-average yield to maturity (YTM), expressed in percentage units. Example: 9.5 means 9.5%, not 0.095.

## Features
All features are calculated from prior observations of the same ISIN only:
- Previous weighted-average yield and price.
- Previous total trade value.
- Days since previous observed trade.
- Count of prior observations in the uploaded sample.
- Mean and standard deviation of up to five prior yields.
- Mean of up to five prior prices and trade values.

## Model comparison
| Model | Test MAE (yield pp) | Test RMSE (yield pp) | Test R² |
|---|---:|---:|---:|
| Previous-yield baseline | 0.3331 | 1.2930 | 0.6648 |
| Ridge | 0.3223 | 1.2515 | 0.6860 |
| Random Forest | 0.3088 | 0.6612 | 0.9124 |
| HistGradientBoosting | 0.3355 | 0.6945 | 0.9033 |

## Exploratory uncertainty interval
A split-conformal absolute-residual interval was calibrated on 26–27 Nov 2026. For the Random Forest, the calibration residual quantile was 0.7066 yield percentage points. Empirical coverage on the two-day test period was 90.0%, with mean interval width 1.4132 percentage points.

This empirical result is not a guarantee for future market data. The time-series observations are dependent, the market can shift, and the sample is very short.

## Subgroup diagnostic
For observations 6 or more calendar days after the prior observed trade (129 test rows), Random Forest MAE was 0.2927 yield percentage points, while the previous-yield baseline MAE was 0.2702. The current experiment therefore does not show that the ML model is better for the sparsest-observation subgroup.

## Known limitations
- The data covers only 11 trading dates.
- The target exists only where trades occurred.
- No verified full CBM Security Master or populated credit ratings have been supplied.
- No historical benchmark curve aligned to every trade date is available.
- There are no independently verified labels for truly non-traded bonds.
- A simplified fixed-rate bullet-bond price is calculated downstream by the Java API. Accrued interest, irregular schedules and configurable day-count conventions are not implemented.

## Appropriate use
Exploratory development and comparison only. Do not use for actual pricing, trading, investment or credit decisions.
