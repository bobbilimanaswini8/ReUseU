#!/bin/bash

echo ""
echo " ============================================"
echo "  CampusSwap - Campus Student Marketplace"
echo " ============================================"
echo ""

# Check Python
if ! command -v python3 &>/dev/null; then
    echo "[ERROR] python3 is not installed."
    echo "        Install it from https://www.python.org/downloads/"
    exit 1
fi

cd "$(dirname "$0")/backend"

echo "[1/3] Installing Python dependencies..."
pip3 install -r requirements.txt --quiet

echo "[2/3] Dependencies ready."
echo "[3/3] Starting Flask server..."
echo ""
echo "  Backend API  : http://localhost:5000"
echo "  Open frontend: frontend/pages/login.html"
echo ""
echo "  Press Ctrl+C to stop the server."
echo ""

python3 app.py
