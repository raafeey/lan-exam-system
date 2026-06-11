# LAN Exam System — Development Launcher
# Opens 3 terminals: backend (Flask), teacher app (Vite), student app (Vite)

$root = $PSScriptRoot

# Ensure backend venv + deps
if (-not (Test-Path "$root\server\venv")) {
    Write-Host "Setting up backend venv..." -ForegroundColor Cyan
    python -m venv "$root\server\venv"
    & "$root\server\venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
    & "$root\server\venv\Scripts\python.exe" -m pip install --quiet -r "$root\server\requirements.txt"
    & "$root\server\venv\Scripts\python.exe" "$root\sample-data\generate_samples.py"
}

# Ensure frontend deps
if (-not (Test-Path "$root\teacher-app\node_modules")) {
    Write-Host "Installing teacher-app deps..." -ForegroundColor Cyan
    Set-Location "$root\teacher-app"; npm install
}
if (-not (Test-Path "$root\student-app\node_modules")) {
    Write-Host "Installing student-app deps..." -ForegroundColor Cyan
    Set-Location "$root\student-app"; npm install
}

Write-Host "Launching 3 dev servers..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\server'; & '$root\server\venv\Scripts\python.exe' app.py"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\teacher-app'; npm run dev"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$root\student-app'; npm run dev"

Start-Sleep -Seconds 3
Write-Host "`nDev servers starting:" -ForegroundColor Green
Write-Host "  Backend:  http://localhost:5000" -ForegroundColor Yellow
Write-Host "  Teacher:  http://localhost:3000/teacher/" -ForegroundColor Yellow
Write-Host "  Student:  http://localhost:3001/student/" -ForegroundColor Yellow
