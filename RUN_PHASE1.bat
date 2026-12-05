@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
  if errorlevel 1 exit /b 1
)
set "PYTHON=%~dp0.venv\Scripts\python.exe"
"%PYTHON%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 exit /b 1
"%PYTHON%" scripts\prepare_dataset.py
if errorlevel 1 exit /b 1
"%PYTHON%" scripts\train_initial_model.py
if errorlevel 1 exit /b 1
echo.
echo YIELDSCOPE Phase 1 completed.
