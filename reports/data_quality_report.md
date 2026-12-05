# YIELDSCOPE – Initial data quality report

## Dataset size
- Clean trade observations: **8,442**
- Unique traded ISINs: **2,062**
- Trading dates: **11** (2026-11-16 to 2026-12-01)
- Rows with a previous observation in this uploaded sample: **6,380**

## Reference-data join
The 01-Dec-2026 NSE file supplied as a supplementary instrument reference is headed **Negotiated Trade Reporting Platform**. It is not labelled as the CBM Security Master, so this package does not misrepresent it as such.
- Reference rows / unique ISINs: **3,712 / 3,712**
- Trade ISINs matched: **658 of 2,062 (31.91%)**
- Trade observations with reference fields: **2,154 of 8,442 (25.52%)**
- Credit ratings populated in this reference report: **0**
Coupon rate was parsed only when the Issue Name contained an explicit percent sign. Missing values were not guessed.

## Yield-curve reference
The RetailBonds snapshot dated 2026-12-04 contains **10 tenor buckets**. It is stored separately and is not joined to earlier trade dates because it is a later-dated snapshot, not a daily historical curve.

## Data-quality flags (not removed)
- Yield observations below 1% or above 25%: **40**
- Price observations below ₹50 or above ₹150: **339**
These are review flags only. They are not automatically discarded because instrument structure and quotation conventions have not yet been verified.

## Important limitations
1. Eleven trading dates are not enough to claim robust real-market generalisation or production-grade calibration.
2. The trade files provide observed yields/prices only for traded instruments on those dates; they do not provide ground-truth prices for bonds that did not trade.
3. Credit ratings are absent from the supplied reference report.
4. The RetailBonds 2026-12-04 curve is a later snapshot and must not be used as a historical feature for November/December 1 labels.
5. The model target in this first phase is the observed weighted-average YTM. A credit-spread target requires benchmark yields aligned to each historical trade date.

## Next data requirement
Obtain the actual CBM Security Master (or another verified static bond reference) and longer historical CBM trade reports. Prefer several months of daily observations. Then confirm coupon, maturity, frequency, day-count and rating fields before final model training.
