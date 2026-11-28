@echo off
cd /d "%~dp0"
python -c "import uvicorn, fastapi" >nul 2>&1
if %errorlevel% neq 0 (
    python -m pip install -r requirements.txt
)
start "" http://127.0.0.1:8000
python -m uvicorn web_app.api_app:app --host 127.0.0.1 --port 8000 --reload
pause
