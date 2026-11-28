#!/bin/bash
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

echo "=================================================================="
echo " Starting ResumeAI Web Application..."
echo "=================================================================="

if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed."
    exit 1
fi

if ! python3 -c "import uvicorn, fastapi" &> /dev/null; then
    echo "Installing required dependencies..."
    python3 -m pip install -r requirements.txt
fi

(sleep 1.5 && (open "http://127.0.0.1:8000" 2>/dev/null || xdg-open "http://127.0.0.1:8000" 2>/dev/null || echo "Open http://127.0.0.1:8000 in your browser")) &

python3 -m uvicorn web_app.api_app:app --host 0.0.0.0 --port 8000 --reload
