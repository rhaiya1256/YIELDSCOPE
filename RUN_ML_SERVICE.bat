@echo off
setlocal
cd /d "%~dp0"

REM Keep YIELDSCOPE dependencies isolated from the user's global Python packages.
if not exist ".venv\Scripts\python.exe" (
  echo Creating YIELDSCOPE virtual environment...
  python -m venv .venv
  if errorlevel 1 exit /b 1
)

set "PYTHON=%~dp0.venv\Scripts\python.exe"
"%PYTHON%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 exit /b 1
"%PYTHON%" -m pip install --disable-pip-version-check -r python_service\requirements.txt
if errorlevel 1 exit /b 1

REM Generate the model if this is the first run and no saved model is present.
if not exist "models\all_trade_random_forest_exploratory.joblib" (
  echo Training the exploratory Random Forest model from the prepared CBM dataset...
  "%PYTHON%" scripts\compare_lagged_models_all_trades.py
  if errorlevel 1 exit /b 1
)

echo.
echo Starting YIELDSCOPE Python ML service on http://127.0.0.1:8000
"%PYTHON%" -m uvicorn python_service.app:app --host 127.0.0.1 --port 8000
