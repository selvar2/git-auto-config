@echo off
title Easy Git Setup - For Beginners
color 0A

echo.
echo ============================================================
echo   EASY GIT SETUP - Just follow the prompts!
echo ============================================================
echo.
echo This will set up Git and SSH for your GitHub account.
echo No technical knowledge required!
echo.
pause

REM Navigate to project root
cd /d "%~dp0.."

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo ERROR: Python is not installed!
    echo.
    echo Please install Python from: https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation!
    echo.
    start https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Run the setup script from src folder
python src\easy_git_setup.py

pause
