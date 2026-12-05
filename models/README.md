# Model artifacts

The trained Random Forest `.joblib` artifact is intentionally not committed as a binary file. Rebuild it reproducibly from the versioned `data/processed/cbm_trades_clean.csv` dataset by running:

```bash
python scripts/compare_lagged_models_all_trades.py
```

The script writes `models/all_trade_random_forest_exploratory.joblib` and `models/all_trade_model_metadata.json`. The Python Docker image performs the same model-comparison script during image build. The model remains exploratory and is not validated as fair value for non-traded bonds.
