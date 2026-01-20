# Git Auto Configuration Tool - PowerShell Wrapper
# This is a wrapper that calls the Python script for developers

param(
    [string]$ConfigFile = "config/git_config.json",
    [switch]$NonInteractive
)

# Navigate to project root
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path -Parent $scriptPath
Set-Location $projectRoot

Write-Host "🚀 Git Auto Configuration Tool (PowerShell Wrapper)" -ForegroundColor Cyan
Write-Host "=" * 50

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "   Please install Python 3.7+ from https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# Check if requirements are installed
if (-not (Test-Path "requirements.txt")) {
    Write-Host "⚠️  requirements.txt not found. Skipping dependency check." -ForegroundColor Yellow
} else {
    Write-Host "📦 Checking Python dependencies..." -ForegroundColor Cyan
    $missing = @()
    
    try {
        python -c "import requests" 2>$null
        if ($LASTEXITCODE -ne 0) {
            $missing += "requests"
        }
    } catch {
        $missing += "requests"
    }
    
    if ($missing.Count -gt 0) {
        Write-Host "⚠️  Missing dependencies: $($missing -join ', ')" -ForegroundColor Yellow
        $install = Read-Host "Install missing dependencies? (Y/n)"
        if ($install -ne "n" -and $install -ne "N") {
            Write-Host "📦 Installing dependencies..." -ForegroundColor Cyan
            pip install -r requirements.txt
        }
    } else {
        Write-Host "✅ All dependencies installed" -ForegroundColor Green
    }
}

# Build command arguments
$scriptArgs = @()
if ($ConfigFile) {
    $scriptArgs += "-c", $ConfigFile
}
if ($NonInteractive) {
    $scriptArgs += "--non-interactive"
}

# Run the Python script from src folder
Write-Host ""
Write-Host "▶️  Running Python script..." -ForegroundColor Cyan
Write-Host ""

python src/git_auto_config.py $scriptArgs

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "❌ Script execution failed with exit code $LASTEXITCODE" -ForegroundColor Red
    exit $LASTEXITCODE
}
