# ------------------------------
# Vegas 2.2 — VENV REBUILD SCRIPT
# ------------------------------

# Stop on error
$ErrorActionPreference = "Stop"

Write-Host "Removing old venv..." -ForegroundColor Yellow
if (Test-Path ".venv") {
    Remove-Item -Recurse -Force ".venv"
}

Write-Host "Creating new Python 3.12 venv..." -ForegroundColor Yellow
py -3.12 -m venv .venv

Write-Host "Activating venv..." -ForegroundColor Yellow
. .\.venv\Scripts\Activate.ps1

Write-Host "Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

Write-Host "Installing requirements.txt..." -ForegroundColor Yellow
pip install -r requirements.txt

Write-Host "`nEnvironment rebuilt successfully." -ForegroundColor Green
Write-Host "To activate later:  .\.venv\Scripts\Activate.ps1"
