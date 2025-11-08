# SingularityEngine Quick Start Scripts

# Windows - Run with default settings
# powershell.exe -File run.ps1

Write-Host "=== SingularityEngine - Black Hole Simulator ===" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "Checking Python installation..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Python not found! Please install Python 3.10+ from python.org" -ForegroundColor Red
    exit 1
}
Write-Host "Found: $pythonVersion" -ForegroundColor Green

# Check Taichi installation
Write-Host "Checking Taichi installation..." -ForegroundColor Yellow
$taichiCheck = python -c "import taichi; print(taichi.__version__)" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Taichi not found. Installing..." -ForegroundColor Yellow
    python -m pip install -U taichi pillow numpy
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to install dependencies!" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "Found Taichi: $taichiCheck" -ForegroundColor Green
}

# Run simulation
Write-Host ""
Write-Host "Starting SingularityEngine..." -ForegroundColor Cyan
Write-Host ""
python main.py
