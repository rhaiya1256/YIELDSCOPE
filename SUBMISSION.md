# Problem 2 — Illiquid Asset Valuation & Uncertainty Calibration

**Candidate Name:** N S Rhaiya  
**Institution & Roll Identifier:** VIT-AP University | [ADD COLLEGE ROLL NUMBER]  
**GitHub Repository Link:** https://github.com/rhaiya1256/YIELDSCOPE  
**Target Commit Hash:** [ADD FINAL COMMIT SHA]

## 1. Problem Definition
Illiquid fixed-income instruments may have few recent transactions, making their current value difficult to infer from market prices. YIELDSCOPE explores a hybrid inference workflow that estimates a bond's subsequent observed weighted-average yield, translates that yield into a simplified fixed-rate bond price and communicates prediction uncertainty. The current model is an exploratory proxy; it is not validated as a fair-value estimator for instruments with no observed trades.

## 2. Solution Approach with Use Case
A user submits an ISIN, illustrative bond terms and nine available lagged-trade features. The Python service estimates weighted-average YTM and returns an exploratory 90% prediction interval. The Java API uses the yield estimate and interval endpoints in a deterministic fixed-rate bullet-bond pricer, returns a price estimate and price bounds, and stores the result for retrieval. The workflow uses prior observations for the same ISIN and a chronological evaluation split to avoid using current or future target data as predictors.

## 3. User Interface Design
The prototype has no graphical UI. Its interface is a REST API: `POST /api/v1/valuations` creates a valuation and `GET /api/v1/valuations/{id}` retrieves it. Example request files are included. The sample uses a synthetic placeholder ISIN and illustrative terms.

## 4. System Architecture & Technical Approach
Python uses Pandas and NumPy for preparation and feature construction, scikit-learn for model experiments, and FastAPI for inference. Nine features summarise previous yield, price, trade value, elapsed days, prior observation count and rolling statistics from up to five prior observations. A previous-yield baseline, Ridge Regression, Random Forest and HistGradientBoosting were compared; Random Forest was the strongest overall candidate on the supplied test window. Split-conformal calibration uses absolute calibration residuals to form a nominal 90% interval. Java 17 / Spring Boot validates requests, calls Python over HTTP, uses `BigDecimal` for simplified fixed-rate bullet-bond cash-flow pricing, and persists records in H2.

## 5. Invariants, Concurrency & Edge Conditions
Lag features are grouped by ISIN and shifted before rolling calculations, so a row's current target is not used in its own predictors. Tests cover independent ISIN histories, absence of current-target leakage, inference health, interval output and invalid input handling. Java pricing tests cover a known pricing example, par pricing, inverse price-yield behaviour and unsupported coupon frequency. Formal concurrent-load tests and production latency targets have not been established.

## 6. Empirical Benchmarks & Performance Metrics
The NSE CBM sample contains 8,442 observations across 11 dates; 6,380 rows have prior same-ISIN history. The chronological split contains 3,656 training, 1,318 calibration and 1,406 test rows. On the two-date test window (30-Nov and 01-Dec-2026), Random Forest achieved MAE 0.3088 yield percentage points, RMSE 0.6612 and R² 0.9124; the previous-yield baseline achieved MAE 0.3331. The Random Forest's nominal 90% interval had 90.0% empirical test coverage and mean width 1.4132 percentage points. The 6+ day recency subgroup contained 129 observations, where Random Forest MAE (0.2927) was worse than baseline MAE (0.2702). The metrics are exploratory because only 11 trading dates are available. Python tests: 6 passed. The candidate's Windows run recorded 4 passing Java tests and successful valuation POST/GET smoke tests; API latency and throughput were not benchmarked.

## 7. Trade-Off Analysis & Scalability Limits
The prototype favours a small two-service architecture over additional infrastructure. H2 is in-memory and does not retain records after restart. At 10× throughput, synchronous Java-to-Python calls, limited history and transient storage are likely constraints. A production design would need durable SQL storage, bounded queues, explicit timeouts/retries, inference-service scaling, observability and load testing. Longer history, verified security reference data and date-aligned benchmark curves are needed before evaluating truly non-traded bonds.

## 8. AI Assistance Audit Log
ChatGPT (OpenAI) was used for design discussion, code drafting, debugging and documentation. An initial Java/Python integration sent a request without a JSON body; FastAPI returned HTTP 422. This was diagnosed from the service logs and corrected by sending an explicit JSON request body. An AI-generated Java integration also used a Jackson 2 package incompatible with the Spring Boot 4 / Jackson 3 dependency set; the import and mapper setup were corrected. A separate early data assumption mislabelled a supplied NTRP report as a CBM Security Master; inspection of the report header corrected the source classification. The code and limitations are documented in `AI_ASSISTANCE_AUDIT.md`.