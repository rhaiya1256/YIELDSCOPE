@echo off
setlocal
cd /d "%~dp0backend"
where mvn >nul 2>nul
if errorlevel 1 (
  echo Maven is not installed or not on PATH.
  exit /b 1
)
where java >nul 2>nul
if errorlevel 1 (
  echo Java is not installed or not on PATH.
  exit /b 1
)
set "YIELDSCOPE_ML_URL=http://127.0.0.1:8000"
echo Starting YIELDSCOPE Java API on http://127.0.0.1:8080
call mvn spring-boot:run
