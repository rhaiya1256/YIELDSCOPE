@echo off
setlocal
cd /d "%~dp0"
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
REM If raw NSE daily reports are present, rebuild the clean dataset; otherwise use the
REM versioned clean dataset included in data\processed.
if exist "data\raw\cbm_trades\cbm_trd*.csv" (
  "%PYTHON%" scripts\prepare_dataset.py
  if errorlevel 1 exit /b 1
) else (
  if not exist "data\processed\cbm_trades_clean.csv" (
    echo Clean CBM dataset is missing. Add NSE daily CBM CSV files under data\raw\cbm_trades.
    exit /b 1
  )
  echo Using the supplied cleaned CBM dataset.
)
"%PYTHON%" scripts\compare_lagged_models_all_trades.py
if errorlevel 1 exit /b 1
"%PYTHON%" -m unittest discover -s tests -v
if errorlevel 1 exit /b 1
echo YIELDSCOPE Phase 2 data and model checks completed.
