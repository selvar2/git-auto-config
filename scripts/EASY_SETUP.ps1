# Easy Git Setup - PowerShell Launcher
# Double-click or run: powershell -ExecutionPolicy Bypass -File EASY_SETUP.ps1

$Host.UI.RawUI.WindowTitle = "Easy Git Setup - For Beginners"

# Navigate to project root
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptPath
Set-Location $projectRoot

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   EASY GIT SETUP - Just follow the prompts!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "This will set up Git and SSH for your GitHub account." -ForegroundColor White
Write-Host "No technical knowledge required!" -ForegroundColor White
Write-Host ""

# Check Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Python is not installed!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install Python from: https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "Make sure to check 'Add Python to PATH' during installation!" -ForegroundColor Yellow
    Write-Host ""
    Start-Process "https://www.python.org/downloads/"
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if GitHub CLI is available
try {
    $ghVersion = gh --version 2>&1
    Write-Host "GitHub CLI found" -ForegroundColor Green
} catch {
    Write-Host ""
    Write-Host "TIP: Install GitHub CLI for the EASIEST setup (no tokens needed!)" -ForegroundColor Yellow
    Write-Host "     Run: winget install GitHub.cli" -ForegroundColor Cyan
    Write-Host "     Or download from: https://cli.github.com/" -ForegroundColor Cyan
    Write-Host ""
}

Write-Host ""
Write-Host "Starting setup..." -ForegroundColor Cyan
Write-Host ""

# Run the Python script from src folder
python src/easy_git_setup.py

Write-Host ""
Read-Host "Press Enter to exit"
