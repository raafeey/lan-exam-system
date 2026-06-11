# LAN Exam System — One-Click Launcher
# Builds frontends, installs backend deps, and starts the Flask server.

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot

function Write-Step($msg) { Write-Host "`n==> $msg" -ForegroundColor Cyan }
function Write-Ok($msg)   { Write-Host "    $msg" -ForegroundColor Green }

Write-Host "============================================" -ForegroundColor Magenta
Write-Host "   LAN Exam System - Launcher" -ForegroundColor Magenta
Write-Host "============================================" -ForegroundColor Magenta

# --- Check prerequisites ---
Write-Step "Checking prerequisites"
try { $py = (python --version) 2>&1; Write-Ok "Python: $py" } catch { Write-Host "Python 3.10+ is required." -ForegroundColor Red; exit 1 }
try { $node = (node --version) 2>&1; Write-Ok "Node: $node" } catch { Write-Host "Node.js 18+ is required." -ForegroundColor Red; exit 1 }

# --- Backend setup ---
Write-Step "Setting up backend (Python venv + deps)"
Set-Location "$root\server"
if (-not (Test-Path "venv")) {
    python -m venv venv
    Write-Ok "Created virtual environment"
}
& "$root\server\venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
& "$root\server\venv\Scripts\python.exe" -m pip install --quiet -r requirements.txt
Write-Ok "Backend dependencies installed"

# --- Generate sample data ---
Write-Step "Generating sample Excel templates"
& "$root\server\venv\Scripts\python.exe" "$root\sample-data\generate_samples.py"

# --- Build teacher app ---
Write-Step "Building Teacher App"
Set-Location "$root\teacher-app"
if (-not (Test-Path "node_modules")) { npm install }
npm run build
Write-Ok "Teacher app built"

# --- Build student app ---
Write-Step "Building Student App"
Set-Location "$root\student-app"
if (-not (Test-Path "node_modules")) { npm install }
npm run build
Write-Ok "Student app built"

# --- Show local IP ---
$localIp = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.*' } | Select-Object -First 1).IPAddress
if (-not $localIp) { $localIp = 'localhost' }

Write-Host "`n============================================" -ForegroundColor Green
Write-Host "   Server starting!" -ForegroundColor Green
Write-Host "   Teacher:  http://localhost:5000/teacher" -ForegroundColor Yellow
Write-Host "   Student:  http://$localIp`:5000/student" -ForegroundColor Yellow
Write-Host "   (Students connect to the Student URL above)" -ForegroundColor Gray
Write-Host "============================================`n" -ForegroundColor Green

# --- Open browser ---
Start-Process "http://localhost:5000/teacher"

# --- Start backend server ---
Set-Location "$root\server"
& "$root\server\venv\Scripts\python.exe" app.py
