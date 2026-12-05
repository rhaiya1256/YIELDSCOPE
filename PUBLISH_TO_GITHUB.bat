@echo off
setlocal EnableExtensions
cd /d "%~dp0"

echo ==========================================================
echo   YIELDSCOPE - Publish complete project to GitHub
echo ==========================================================
echo.
where git >nul 2>nul
if errorlevel 1 (
  echo ERROR: Git is not installed or not on PATH.
  echo Install Git for Windows, reopen this window, and run again.
  pause
  exit /b 1
)

echo Enter your official VIT-AP college roll number.
echo This will be inserted into SUBMISSION.md before publishing.
set /p "ROLL=College roll number: "
if "%ROLL%"=="" (
  echo ERROR: Roll number cannot be blank.
  pause
  exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -Command "$p='%~dp0SUBMISSION.md'; $c=Get-Content -Raw -LiteralPath $p; $c=$c.Replace('[ADD COLLEGE ROLL NUMBER]', '%ROLL%'); Set-Content -LiteralPath $p -Value $c -NoNewline -Encoding UTF8"
if errorlevel 1 (
  echo ERROR: Could not update SUBMISSION.md.
  pause
  exit /b 1
)

set "REPO_DIR=%USERPROFILE%\Desktop\YIELDSCOPE_GITHUB_REPO"
if not exist "%REPO_DIR%\.git" (
  if exist "%REPO_DIR%" (
    echo ERROR: %REPO_DIR% already exists but is not a Git repository.
    echo Rename or remove that folder, then run this script again.
    pause
    exit /b 1
  )
  echo Cloning https://github.com/rhaiya1256/YIELDSCOPE.git ...
  git clone https://github.com/rhaiya1256/YIELDSCOPE.git "%REPO_DIR%"
  if errorlevel 1 goto :git_error
) else (
  echo Updating existing local clone...
  git -C "%REPO_DIR%" pull --ff-only origin main
  if errorlevel 1 goto :git_error
)

echo.
echo Copying the complete project (source, data, trained models, tests and reports)...
robocopy "%~dp0." "%REPO_DIR%" /E /R:1 /W:1 /XD ".git" ".venv" "venv" "__pycache__" "backend\target" /XF "*.pyc" "*.zip"
if %ERRORLEVEL% GEQ 8 goto :copy_error

cd /d "%REPO_DIR%"
git add -A
echo.
git status --short
echo.
set /p "CONFIRM=Commit and push these YIELDSCOPE files to GitHub? (Y/N): "
if /I not "%CONFIRM%"=="Y" (
  echo Cancelled. Files are copied to %REPO_DIR% but not pushed.
  pause
  exit /b 0
)

git commit -m "Submit YIELDSCOPE Problem 2 solution"
if errorlevel 1 (
  echo ERROR: Git commit failed. Check your Git user.name and user.email configuration.
  echo Configure them with: git config --global user.name "Your Name"
  echo                      git config --global user.email "Your GitHub email"
  pause
  exit /b 1
)
git push -u origin main
if errorlevel 1 goto :git_error

echo.
echo ==========================================================
echo   YIELDSCOPE PUSHED SUCCESSFULLY
echo ==========================================================
echo Repository: https://github.com/rhaiya1256/YIELDSCOPE
echo Frozen commit SHA:
git rev-parse HEAD
echo.
echo IMPORTANT: Copy the SHA above and submit it to the campus coordinator.
echo Do not push any more commits after submitting that SHA.
echo The Target Commit Hash line in SUBMISSION.md is a placeholder because
 echo a commit cannot contain its own hash; provide the exact SHA separately.
pause
exit /b 0

:copy_error
echo ERROR: Robocopy reported a copy failure. No commit was created.
pause
exit /b 1

:git_error
echo ERROR: Git operation failed. Check GitHub sign-in / Git Credential Manager,
echo repository access, and your internet connection. No final SHA was issued.
pause
exit /b 1
