# MediaCentral AI Assistant - Quick Start Script
# This script starts both backend and frontend servers

Write-Host "🚀 Starting MediaCentral AI Assistant..." -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-not (Test-Path "avidmcpserver\.venv\Scripts\python.exe")) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    
    Push-Location avidmcpserver
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Pop-Location
    
    Write-Host "✅ Virtual environment created" -ForegroundColor Green
}

# Check if .env file exists
if (-not (Test-Path "avidmcpserver\.env")) {
    Write-Host "⚠️  Warning: .env file not found in avidmcpserver/" -ForegroundColor Yellow
    Write-Host "   Please copy .env.example to .env and configure it" -ForegroundColor Yellow
    Write-Host ""
}

# Check if node_modules exists
if (-not (Test-Path "avidmcpui\node_modules")) {
    Write-Host "📦 Installing frontend dependencies..." -ForegroundColor Yellow
    
    Push-Location avidmcpui
    npm install
    Pop-Location
    
    Write-Host "✅ Frontend dependencies installed" -ForegroundColor Green
}

Write-Host "Starting services..." -ForegroundColor Cyan
Write-Host ""

# Start backend server in new window
Write-Host "🔧 Starting Backend Server..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", `
    "cd '$PSScriptRoot\avidmcpserver'; .\.venv\Scripts\Activate.ps1; uvicorn main:app --reload --host 0.0.0.0 --port 8000"

# Wait for backend to initialize
Write-Host "⏳ Waiting for backend to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Check if backend is running
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -Method GET -TimeoutSec 2
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Backend Server Running" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️  Backend may still be starting..." -ForegroundColor Yellow
}

# Start frontend server in new window
Write-Host "🎨 Starting Frontend Server..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", `
    "cd '$PSScriptRoot\avidmcpui'; npm run dev"

# Wait for frontend to initialize
Write-Host "⏳ Waiting for frontend to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "✅ Services Started Successfully!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Backend API:  " -NoNewline
Write-Host "http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Docs:     " -NoNewline
Write-Host "http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "Frontend UI:  " -NoNewline
Write-Host "http://localhost:5173" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop this script (servers will continue running)" -ForegroundColor Yellow
Write-Host "To stop servers, close their PowerShell windows" -ForegroundColor Yellow
Write-Host ""

# Keep script running
Write-Host "Press any key to exit..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
