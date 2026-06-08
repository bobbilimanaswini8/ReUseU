@echo off
title CampusSwap - Backend Server

echo.
echo  ============================================
echo   CampusSwap - Campus Student Marketplace
echo  ============================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo         Download from https://www.python.org/downloads/
    pause
    exit /b 1
)

:: Go to backend folder
cd /d "%~dp0backend"

:: Install dependencies
echo [1/3] Installing Python dependencies...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)

echo [2/3] Dependencies ready.
echo [3/3] Starting Flask server...
echo.
echo  Backend API  : http://localhost:5000
echo  Open frontend: frontend/pages/login.html
echo.
echo  Press Ctrl+C to stop the server.
echo.

python app.py

pause
