# Avengers Hospital – Run Backend (FastAPI) & Frontend (Vite)
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$Py = "$Root\.venv\Scripts\python.exe"

Write-Host "Starting FastAPI backend on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
$backend = Start-Process -FilePath $Py -ArgumentList "$Root\scripts\run_backend.py" -WorkingDirectory $Root -PassThru

Write-Host "Starting React Vite frontend on http://localhost:5173 ..." -ForegroundColor Cyan
try {
    cmd /c "cd /d `"$Root\frontend`" && npm.cmd run dev"
} finally {
    if ($backend -and -not $backend.HasExited) {
        Stop-Process -Id $backend.Id -Force
    }
}
