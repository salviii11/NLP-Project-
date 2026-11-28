@echo off
REM ==============================================================================
REM Self-Healing 1-Click Startup Script for ResumeAI (Windows)
REM Works on any Windows machine!
REM ==============================================================================

cd /d "%~dp0"

echo ==================================================================
echo  Starting ResumeAI Web Application on Windows...
echo ==================================================================

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not added to PATH.
    echo Please install Python 3 from https://www.python.org/downloads/
    pause
    exit /b
)

REM Check if uvicorn is installed
python -c "import uvicorn, fastapi" >nul 2>&1
if %errorlevel% neq 0 (
    echo First-time setup detected. Installing required packages...
    python -m pip install -r requirements.txt
)

echo.
echo Launching application at http://127.0.0.1:8000 ...
start "" http://127.0.0.1:8000
echo.
echo Server is running. Press Ctrl+C in this window to stop.
echo.

python -m uvicorn web_app.api_app:app --host 127.0.0.1 --port 8000 --reload
pause
