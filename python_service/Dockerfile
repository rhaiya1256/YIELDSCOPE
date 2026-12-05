FROM python:3.13.2-slim
WORKDIR /app
COPY requirements.txt /app/requirements.txt
COPY python_service/requirements.txt /app/python_service/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt \
    && pip install --no-cache-dir -r /app/python_service/requirements.txt
# Rebuild the exploratory model inside the image from the versioned clean CBM dataset.
COPY data/processed/cbm_trades_clean.csv /app/data/processed/cbm_trades_clean.csv
COPY scripts/compare_lagged_models_all_trades.py /app/scripts/compare_lagged_models_all_trades.py
RUN python /app/scripts/compare_lagged_models_all_trades.py
COPY python_service /app/python_service
EXPOSE 8000
CMD ["uvicorn", "python_service.app:app", "--host", "0.0.0.0", "--port", "8000"]
