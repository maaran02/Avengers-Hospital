# Avengers Hospital – Prepare & Optionally Upload LoRA Adapter to Hugging Face Hub
param(
    [string]$RepoId = $env:HF_REPO_ID,
    [switch]$Upload
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Py = "$Root\.venv\Scripts\python.exe"

Write-Host "Verifying model/ directory contents..." -ForegroundColor Cyan
$required = @(
    "$Root\model\adapter\adapter_config.json",
    "$Root\model\tokenizer\tokenizer_config.json",
    "$Root\model\README.md",
    "$Root\model\infer_demo.py"
)
foreach ($f in $required) {
    if (-not (Test-Path $f)) {
        Write-Error "Missing required model artifact: $f"
        exit 1
    }
}

Write-Host "Running reproducible inference smoke check..." -ForegroundColor Cyan
& $Py "$Root\model\infer_demo.py"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if ($Upload) {
    if (-not $env:HF_TOKEN) {
        Write-Error "HF_TOKEN environment variable is not set. Set `$env:HF_TOKEN before uploading."
        exit 1
    }
    if (-not $RepoId) {
        Write-Error "Provide -RepoId 'username/avengers-hospital-patient-slm-lora' or set HF_REPO_ID."
        exit 1
    }
    Write-Host "Uploading LoRA adapter package to Hugging Face Hub ($RepoId)..." -ForegroundColor Cyan
    & $Py -c "from huggingface_hub import HfApi; api = HfApi(); api.create_repo(repo_id='$RepoId', exist_ok=True); api.upload_folder(folder_path=r'$Root\model', repo_id='$RepoId', repo_type='model')"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Write-Host "Upload complete: https://huggingface.co/$RepoId" -ForegroundColor Green
} else {
    Write-Host "Model package verified locally. Pass -Upload -RepoId '<user>/<repo>' with `$env:HF_TOKEN set to publish." -ForegroundColor Yellow
}
