# MediaCentral AI Assistant - Stop Script
# This script stops both backend and frontend servers

Write-Host "🛑 Stopping MediaCentral AI Assistant..." -ForegroundColor Yellow
Write-Host ""

# Find and kill backend processes (uvicorn on port 8000)
Write-Host "Stopping Backend Server..." -ForegroundColor Cyan
$backendProcesses = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | 
    Select-Object -ExpandProperty OwningProcess | 
    Get-Process -ErrorAction SilentlyContinue

if ($backendProcesses) {
    $backendProcesses | Stop-Process -Force
    Write-Host "✅ Backend Server Stopped" -ForegroundColor Green
} else {
    Write-Host "ℹ️  Backend Server not running" -ForegroundColor Gray
}

# Find and kill frontend processes (vite on port 5173)
Write-Host "Stopping Frontend Server..." -ForegroundColor Cyan
$frontendProcesses = Get-NetTCPConnection -LocalPort 5173 -ErrorAction SilentlyContinue | 
    Select-Object -ExpandProperty OwningProcess | 
    Get-Process -ErrorAction SilentlyContinue

if ($frontendProcesses) {
    $frontendProcesses | Stop-Process -Force
    Write-Host "✅ Frontend Server Stopped" -ForegroundColor Green
} else {
    Write-Host "ℹ️  Frontend Server not running" -ForegroundColor Gray
}

Write-Host ""
Write-Host "✅ All services stopped" -ForegroundColor Green
Write-Host ""
