# Algebra Academy Startup Script for Windows PowerShell
$ErrorActionPreference = "Stop"

$scriptDir = $PSScriptRoot
Set-Location $scriptDir

Write-Host "============================================" -ForegroundColor Cyan
Write-Host " Starting Algebra Academy..." -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

# 1. Locate or initialize Python environment
$pyBin = Join-Path $scriptDir ".venv\Scripts\python.exe"
if (-not (Test-Path $pyBin)) {
    Write-Host "[Backend] Virtual environment not found. Initializing .venv..." -ForegroundColor Yellow
    python -m venv (Join-Path $scriptDir ".venv")
    if (-not (Test-Path $pyBin)) {
        Write-Host "[Error] Failed to create .venv. Please ensure Python is installed and on PATH." -ForegroundColor Red
        Exit 1
    }
    Write-Host "[Backend] Installing requirements..." -ForegroundColor Yellow
    & $pyBin -m pip install --upgrade pip
    & $pyBin -m pip install -r (Join-Path $scriptDir "backend\requirements.txt")
}

# 2. Check frontend dependencies
$nodeModules = Join-Path $scriptDir "frontend\node_modules"
if (-not (Test-Path $nodeModules)) {
    Write-Host "[Frontend] Installing npm packages..." -ForegroundColor Yellow
    Push-Location (Join-Path $scriptDir "frontend")
    try {
        & npm.cmd install
    } finally {
        Pop-Location
    }
}

# 3. Start Backend (FastAPI / Uvicorn)
Write-Host "[Backend] Starting FastAPI at http://localhost:8000..." -ForegroundColor Green
$backendProcess = Start-Process `
    -FilePath $pyBin `
    -ArgumentList "-m", "uvicorn", "app.main:app_factory", "--factory", "--port", "8000", "--reload" `
    -WorkingDirectory (Join-Path $scriptDir "backend") `
    -PassThru

# 4. Start Frontend (Vite)
Write-Host "[Frontend] Starting Vite at http://localhost:5173..." -ForegroundColor Green
$frontendProcess = Start-Process `
    -FilePath "cmd.exe" `
    -ArgumentList "/c", "npm run dev" `
    -WorkingDirectory (Join-Path $scriptDir "frontend") `
    -PassThru

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host " Algebra Academy is running!" -ForegroundColor Green
Write-Host " - Frontend (UI): http://localhost:5173" -ForegroundColor White
Write-Host " - Backend (API): http://localhost:8000" -ForegroundColor White
Write-Host " - API Docs:     http://localhost:8000/api/docs" -ForegroundColor White
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Press [Ctrl+C] to stop both servers." -ForegroundColor Yellow
Write-Host ""

# 5. Monitor and handle cleanup on exit / Ctrl+C
try {
    while (-not $backendProcess.HasExited -and -not $frontendProcess.HasExited) {
        Start-Sleep -Milliseconds 500
    }
} finally {
    Write-Host "`nShutting down Algebra Academy..." -ForegroundColor Yellow
    if ($backendProcess -and -not $backendProcess.HasExited) {
        & taskkill /PID $backendProcess.Id /T /F *> $null
    }
    if ($frontendProcess -and -not $frontendProcess.HasExited) {
        & taskkill /PID $frontendProcess.Id /T /F *> $null
    }
    Write-Host "Stopped." -ForegroundColor Gray
}
