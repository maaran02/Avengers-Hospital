# Avengers Hospital – Dataset Analysis, Auto-Config, Training & Evaluation
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$Py = "$Root\.venv\Scripts\python.exe"
if (-not (Test-Path $Py)) {
    Write-Error "Virtual environment missing. Run scripts\setup.ps1 first."
    exit 1
}

Write-Host "[1/4] Validating dataset..." -ForegroundColor Cyan
& $Py "$Root\scripts\validate_dataset.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "[2/4] Analyzing dataset..." -ForegroundColor Cyan
& $Py "$Root\scripts\analyse_dataset.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "[3/4] Computing dataset-aware & hardware-aware training config..." -ForegroundColor Cyan
& $Py "$Root\scripts\configure_training.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "[4/4] Starting genuine LoRA fine-tuning..." -ForegroundColor Cyan
& $Py "$Root\scripts\train_model.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "[5/5] Evaluating on held-out test set..." -ForegroundColor Cyan
& $Py "$Root\scripts\evaluate_model.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Training and evaluation complete!" -ForegroundColor Green
