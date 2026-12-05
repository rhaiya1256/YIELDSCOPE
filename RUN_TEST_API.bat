@echo off
setlocal
cd /d "%~dp0"
echo Sending sample valuation request to YIELDSCOPE Java API...
curl.exe -i -X POST http://127.0.0.1:8080/api/v1/valuations -H "Content-Type: application/json" --data-binary "@examples\api_valuation_request.json"
echo.
pause
