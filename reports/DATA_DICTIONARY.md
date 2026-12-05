# Data dictionary – first YIELDSCOPE dataset

## Core trade columns

| Column | Meaning |
|---|---|
| `trade_date` | Date of the CBM daily trade observation |
| `isin` | Instrument identifier |
| `last_trade_price_rs` | Last trade price reported for the row |
| `last_trade_value_lakhs` | Last trade value, rupees in lakhs |
| `total_trade_value_lakhs` | Total trade value, rupees in lakhs |
| `last_trade_yield_pct` | Last trade annualised YTM, percent |
| `target_weighted_average_price_rs` | Same-day weighted average price; label/reference, not predictor |
| `target_weighted_average_yield_pct` | Same-day weighted average YTM; initial ML target |

## Lagged predictor columns

| Column | Meaning |
|---|---|
| `previous_trade_date` | Previous observed date for this ISIN within the uploaded sample |
| `previous_yield_pct` | Previous observed weighted-average yield |
| `previous_price_rs` | Previous observed weighted-average price |
| `previous_total_trade_value_lakhs` | Previous observed total trade value |
| `prior_observation_count` | Number of earlier observations for the ISIN in this sample |
| `days_since_previous_trade` | Calendar days since the previous observed row |
| `prior_5obs_mean_yield_pct` | Mean yield across up to five prior observations only |
| `prior_5obs_std_yield_pct` | Standard deviation across up to five prior observations only |
| `prior_5obs_mean_price_rs` | Mean price across up to five prior observations only |
| `prior_5obs_mean_trade_value_lakhs` | Mean total trade value across up to five prior observations only |
| `has_prior_trade_history_in_sample` | Whether any earlier observation exists in the supplied date window |

## Supplementary NTRP fields

NTRP fields are suffixed `_ntrp` and are joined by ISIN only where a match exists. `coupon_rate_ntrp_pct` is extracted only when the Issue Name contains an explicit `%` symbol. Credit rating is not populated in the supplied report.

## Review flags

- `flag_yield_review_lt_1_or_gt_25_pct`
- `flag_price_review_lt_50_or_gt_150_rs`

These flags identify observations for investigation. They do not mean observations are wrong or should be removed.
