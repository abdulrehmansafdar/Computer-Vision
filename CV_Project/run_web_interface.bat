@echo off
REM Brain Tumor Classification Web Interface Startup Script
REM This script starts the Flask web app for model demonstration

echo.
echo ================================================
echo  Brain Tumor Classification Web Interface
echo ================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Check if model exists
if not exist "outputs\classification\best_model.pth" (
    echo.
    echo WARNING: Model file not found!
    echo Path: outputs\classification\best_model.pth
    echo.
    echo Please train the model first:
    echo   python src\classification\train.py
    echo.
    pause
    exit /b 1
)

echo Model found: outputs\classification\best_model.pth
echo.
echo Starting Flask application...
echo.

REM Start the Flask app
python src\classification\web_interface\app.py

REM If app exits, show message
echo.
echo Application stopped.
pause
