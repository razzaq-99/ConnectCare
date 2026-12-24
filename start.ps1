# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
param([switch]$Quick)
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot
$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    py -3.12 -m venv .venv
    if ($LASTEXITCODE) { throw "Install Python 3.12 with the Python launcher." }
}
& $python -m pip install -r requirements-dev.txt
if ($LASTEXITCODE) { throw "Dependency installation failed." }
if (Test-Path ".env") {
    & $python -m scripts.setup
} elseif ($Quick) {
    & $python -m scripts.setup --quick
} else {
    & $python -m scripts.setup --create-db
}
if ($LASTEXITCODE) { throw "Database initialization failed. Inspect the database URL and PostgreSQL service." }
& $python run.py
