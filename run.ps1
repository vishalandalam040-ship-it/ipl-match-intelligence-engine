# One-command local run script for IPL & T20 Match-Intelligence Engine
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = "C:\Users\DELL\AppData\Local\Python\bin\python.exe"
if (-not (Test-Path $Python)) { $Python = "python" }

Write-Host "1. Seeding offline dataset..." -ForegroundColor Cyan
& $Python "$Root\scripts\seed_data.py"

Write-Host "2. Starting FastAPI backend on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
$BackendJob = Start-Process -FilePath $Python -ArgumentList "-m uvicorn app.main:app --host 127.0.0.1 --port 8000" -WorkingDirectory "$Root\backend" -PassThru

Write-Host "3. Starting React/Vite frontend on http://127.0.0.1:5173 ..." -ForegroundColor Cyan
Set-Location "$Root\frontend"
if (-not (Test-Path "node_modules")) {
    npm install
}
npm run dev
