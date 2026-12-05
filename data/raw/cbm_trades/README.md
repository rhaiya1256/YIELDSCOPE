# Raw CBM trade reports

The clean, reproducible model input is provided at `data/processed/cbm_trades_clean.csv`.

To rerun the full raw-to-clean preprocessing stage, download the 11 NSE Corporate Bond Market daily Bhavcopy CSV reports used in this experiment from:
https://www.nseindia.in/all-reports-debt#cr_debt_cb

Place the files in this folder with names matching `cbm_trd*.csv`, then run `python scripts/prepare_dataset.py` or `RUN_PHASE2.bat`.
