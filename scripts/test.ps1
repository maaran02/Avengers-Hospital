# Avengers Hospital – Automated Tests & Final Validation
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$Py = "$Root\.venv\Scripts\python.exe"
if (-not (Test-Path $Py)) {
    Write-Error "Virtual environment missing. Run scripts\setup.ps1 first."
    exit 1
}

Write-Host "[1/2] Running pytest & Vitest suite..." -ForegroundColor Cyan
& $Py "$Root\scripts\run_all_tests.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "[2/2] Running final validation report..." -ForegroundColor Cyan
& $Py "$Root\scripts\final_validation.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "All tests and final validation passed!" -ForegroundColor Green
