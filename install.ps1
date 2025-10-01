# BSAP Simulator Pro - Installation Script
# Run this script to install all dependencies

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "BSAP Simulator Pro - Installation" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Python not found. Please install Python 3.8 or higher." -ForegroundColor Red
    exit 1
}
Write-Host "Found: $pythonVersion" -ForegroundColor Green
Write-Host ""

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install dependencies." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Dependencies installed successfully!" -ForegroundColor Green
Write-Host ""

# Check if parent pybsap is accessible
Write-Host "Checking pybsap library access..." -ForegroundColor Yellow
$parentPath = Split-Path -Parent $PSScriptRoot
$pybsapPath = Join-Path $parentPath "pybsap"

if (Test-Path $pybsapPath) {
    Write-Host "Found pybsap library at: $pybsapPath" -ForegroundColor Green
} else {
    Write-Host "WARNING: pybsap library not found in expected location." -ForegroundColor Yellow
    Write-Host "The application may not run correctly." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "To run the application:" -ForegroundColor Cyan
Write-Host "  python main.py" -ForegroundColor White
Write-Host ""
Write-Host "For help, see:" -ForegroundColor Cyan
Write-Host "  README.md" -ForegroundColor White
Write-Host "  GETTING_STARTED.md" -ForegroundColor White
Write-Host ""
