# Avengers Hospital – Setup Script (Windows PowerShell 5.1 Compatible)
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "[1/4] Checking Python..." -ForegroundColor Cyan
$PythonExe = $null
$PyLauncherArgs = @()
if (Test-Path "$Root\.venv\Scripts\python.exe") {
    $PythonExe = "$Root\.venv\Scripts\python.exe"
} else {
    $candidates = @(
        "$env:LocalAppData\Programs\Python\Python311\python.exe",
        "$env:LocalAppData\Programs\Python\Python312\python.exe",
        "$env:LocalAppData\Programs\Python\Python310\python.exe"
    )
    $SysPy = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
    if ($SysPy) {
        Write-Host "Creating virtual environment at .venv using $SysPy..."
        & $SysPy -m venv "$Root\.venv"
        $PythonExe = "$Root\.venv\Scripts\python.exe"
    } else {
        $pyCmd = Get-Command py -ErrorAction SilentlyContinue
        $pythonCmd = Get-Command python -ErrorAction SilentlyContinue
        if ($pyCmd) {
            Write-Host "Creating virtual environment at .venv using py -3..."
            & py -3 -m venv "$Root\.venv"
            $PythonExe = "$Root\.venv\Scripts\python.exe"
        } elseif ($pythonCmd -and ($pythonCmd.Source -notlike "*WindowsApps*")) {
            Write-Host "Creating virtual environment at .venv using $($pythonCmd.Source)..."
            & $pythonCmd.Source -m venv "$Root\.venv"
            $PythonExe = "$Root\.venv\Scripts\python.exe"
        } else {
            Write-Error "Python 3.10-3.12 not found. Install Python 3.11 first (e.g., from python.org) and re-run setup.ps1."
            exit 1
        }
    }
}

Write-Host "[2/4] Verifying Python packages..." -ForegroundColor Cyan
& $PythonExe -c "import fastapi, transformers, peft, torch, pytest" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing Python dependencies..."
    & $PythonExe -m pip install --upgrade pip
    & "$Root\.venv\Scripts\pip.exe" install torch --index-url https://download.pytorch.org/whl/cpu
    & "$Root\.venv\Scripts\pip.exe" install -r "$Root\backend\requirements.txt"
} else {
    Write-Host "Python dependencies already installed." -ForegroundColor Green
}

Write-Host "[3/4] Checking Node.js & Frontend packages..." -ForegroundColor Cyan
if (-not (Test-Path "$Root\frontend\node_modules")) {
    cmd /c "cd /d `"$Root\frontend`" && npm.cmd install"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} else {
    Write-Host "Frontend node_modules already present." -ForegroundColor Green
}

Write-Host "[4/4] Validating dataset..." -ForegroundColor Cyan
& $PythonExe "$Root\scripts\validate_dataset.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Setup complete!" -ForegroundColor Green
