# AI Assistance Audit Log — YIELDSCOPE

## Tools used
- ChatGPT (OpenAI): problem interpretation, architecture planning, Python/Java code drafting, debugging support, test design discussion and documentation review.
- Python, Pandas, NumPy, scikit-learn, FastAPI, Spring Boot, Maven and local command-line tools were used to implement or verify the prototype. AI assistance was not treated as a substitute for test evidence.

## Examples of AI-assisted errors, diagnosis and correction

### 1. Incorrect classification of a supplementary NSE report
- **Initial assumption:** A supplied file named `Corporate_bond_report_01-Dec-2026.csv` was initially described as the CBM Security Master.
- **Diagnosis:** Inspection of the report header identified it as a Negotiated Trade Reporting Platform (NTRP) report. Its 3,712 reference ISINs overlap with 658 of the 2,062 CBM trade ISINs (31.91%). It contains no populated credit ratings.
- **Correction:** The pipeline labels this as a supplementary NTRP reference, not the CBM Security Master. It joins only matching ISINs and does not infer missing ratings. The 04-Dec-2026 RetailBonds yield-curve snapshot is kept separate because it is not a historical curve aligned to earlier trade dates.

### 2. Java/Python request body and Jackson version mismatch
- **Initial issue:** An early generated Java/Python integration sent a request without a JSON body; FastAPI logged HTTP 422 because the required request body was missing.
- **Diagnosis and correction:** The request path was revised to construct and send an explicit UTF-8 JSON body. A separate generated Java implementation imported the Jackson 2 `com.fasterxml.jackson.databind` package, which did not match the Spring Boot 4 / Jackson 3 dependencies in this project. The code was updated to use Jackson 3's `tools.jackson.databind.json.JsonMapper` API.
- **Verification evidence:** The project owner's Windows run recorded a successful Maven test run (4 Java tests) and an end-to-end valuation POST returning HTTP 201, followed by a successful GET retrieval returning HTTP 200. These are candidate-machine results; the current container used for this packaging pass does not have Maven installed.

## Human review and limitations
The project owner remains responsible for reviewing model assumptions, validating financial conventions and reproducing results. The supplied model is exploratory: it predicts observed weighted-average YTM for bonds with prior trade history, not a verified fair value for non-traded bonds. Automated tests do not replace domain validation, longer-horizon backtesting, load testing or independent review before production use.
