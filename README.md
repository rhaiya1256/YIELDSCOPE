# YIELDSCOPE — Liquidity-Aware Fixed-Income Valuation

**Yubi Engineering Campus Challenge · Problem 2: Illiquid Asset Valuation & Uncertainty Calibration**

YIELDSCOPE is an exploratory hybrid prototype. Python prepares bond-trading history, trains a yield-estimation model and produces an uncertainty interval. A Java 17 / Spring Boot API calls the Python inference service, applies a simplified fixed-rate bond-pricing calculation and stores the valuation response.

> **Scope:** The ML model estimates the next observed weighted-average YTM for a bond with prior trade history. It has not been validated as a fair-value estimator for a bond that has not traded. Outputs and intervals are exploratory, not investment or trading advice.

## Implemented
- 11 NSE Corporate Bond Market daily trade reports combined into a clean dataset.
- ISIN/date cleaning, duplicate removal, data-quality flags and feature engineering.
- Nine lagged features calculated per ISIN using only earlier observations.
- Chronological comparison of a previous-yield baseline, Ridge Regression, Random Forest and HistGradientBoosting.
- Split-conformal prediction interval with a nominal 90% coverage target.
- FastAPI inference service and Java Spring Boot valuation API.
- Simplified fixed-rate bullet-bond pricing using Java `BigDecimal`.
- Python and Java tests, example requests, model card and data-quality report.

## Data and model results
Primary dataset: NSE Corporate Bond Market daily reports, 16-Nov-2026 through 01-Dec-2026.

| Item | Value |
|---|---:|
| Clean CBM trade observations | 8,442 |
| Unique ISINs | 2,062 |
| Trading dates | 11 |
| Rows with prior same-ISIN history | 6,380 |
| Train / calibration / test | 3,656 / 1,318 / 1,406 |

| Model | Test MAE (yield pp) | Test RMSE (yield pp) | R² |
|---|---:|---:|---:|
| Previous-yield baseline | 0.3331 | 1.2930 | 0.6648 |
| Ridge Regression | 0.3223 | 1.2515 | 0.6860 |
| **Random Forest** | **0.3088** | **0.6612** | **0.9124** |
| HistGradientBoosting | 0.3355 | 0.6945 | 0.9033 |

The Random Forest nominal 90% interval had 90.0% empirical coverage and mean width 1.4132 percentage points on the two-day test window. Results are exploratory, not production-grade valuation accuracy.

## Run on Windows
From the repository root:

```bat
RUN_PHASE2.bat
```

This creates a local virtual environment if needed, installs pinned Python dependencies, rebuilds the processed dataset from the included NSE daily files, compares models and runs Python tests.

To start the local API integration, open two Command Prompt windows:

```bat
RUN_ML_SERVICE.bat
RUN_JAVA_API.bat
```

Then run the sample valuation request:

```bat
RUN_TEST_API.bat
```

The sample ISIN and bond terms are synthetic smoke-test values. The API runs at `http://127.0.0.1:8080` and the ML service at `http://127.0.0.1:8000`.

## Run with Docker
With Docker Engine and Docker Compose installed:

```bash
docker compose up --build
```

The Python image retrains the exploratory model from the committed clean CBM dataset during image build. Compose starts the Python and Java APIs and submits a sample valuation request through the Java API. The container build was not independently verified in the current environment; verify it on the submission machine before claiming a tested container deployment.

## Repository structure
- `backend/`: Java Spring Boot API and pricing engine
- `python_service/`: FastAPI inference service
- `scripts/`: dataset preparation, model comparison and prediction
- `data/raw/`: daily NSE CBM trade files and supplementary reference files
- `data/processed/`: prepared clean and enriched datasets
- `tests/`: automated Python and Java tests
- `reports/`: model results, data dictionary, data-quality report and model card
- `examples/`: sample API and prediction requests

## Verification record
- Python tests: 6 passed in the recorded project run.
- Dataset preparation: 8,442 clean rows, 2,062 ISINs and 6,380 rows with prior history.
- Model comparison: the metrics above were reproduced in the recorded run.
- Candidate Windows run: 4 Java tests passed; valuation POST returned HTTP 201 and GET retrieval returned HTTP 200.
- Maven and Docker were not installed in the current packaging environment, so those paths were not independently rerun here.

## Limitations
Only 11 trading dates are available. The supplementary NSE security reference reports are NTRP reports, not the CBM Security Master, and the 04-Dec-2026 RetailBonds curve is a later-dated snapshot rather than a historical curve. The current model has not been validated on truly non-traded instruments. The Java pricer supports a simplified fixed-rate bullet-bond scope; accrued interest, irregular schedules, amortisation, callable/puttable features and configurable day-count conventions are not implemented. H2 is in-memory. No production load, latency or throughput benchmark has been completed.

Do not use this prototype for actual investment, lending, pricing or trading decisions.
