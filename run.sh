#!/bin/bash
# ==============================================================================
# Self-Healing 1-Click Startup Script for ResumeAI (Mac & Linux)
# Works on any machine! Automatically sets up dependencies if missing.
# ==============================================================================

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

echo "=================================================================="
echo " 🚀 Starting ResumeAI Web Application..."
echo " Project Directory: $PROJECT_DIR"
echo "=================================================================="

# 1. Check Python 3
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not found. Please install Python 3 (https://www.python.org/downloads/)."
    exit 1
fi

echo "✓ Python 3 detected: $(python3 --version)"

# 2. Check if uvicorn is available, otherwise install dependencies
if ! python3 -c "import uvicorn, fastapi" &> /dev/null; then
    echo "📦 First-time setup detected: Installing required packages from requirements.txt..."
    python3 -m pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "Trying user installation..."
        python3 -m pip install --user -r requirements.txt
    fi
fi

# 3. Automatically launch browser
(sleep 1.5 && (open "http://127.0.0.1:8000" 2>/dev/null || xdg-open "http://127.0.0.1:8000" 2>/dev/null || echo "Open http://127.0.0.1:8000 in your browser")) &

echo ""
echo "🌐 Web Application running at: http://127.0.0.1:8000"
echo "👉 Press Ctrl + C to stop the server."
echo ""

# 4. Start Server
python3 -m uvicorn web_app.api_app:app --host 127.0.0.1 --port 8000 --reload
