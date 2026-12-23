# Create the local virtual environment and install the UI's dependencies.
# Run once after cloning, then launch with .\start.ps1 (or KittenTTS.bat).
$ErrorActionPreference = 'Stop'

$root = $PSScriptRoot
$venv = Join-Path $root '.venv'
$python = Join-Path $venv 'Scripts\python.exe'

if (-not (Test-Path $python)) {
    Write-Host 'Creating virtual environment (.venv) ...' -ForegroundColor Cyan
    $pyLauncher = Get-Command py -ErrorAction SilentlyContinue
    if ($pyLauncher) {
        & py -3.12 -m venv $venv
    } else {
        & python -m venv $venv
    }
    if (-not (Test-Path $python)) {
        throw 'Could not create .venv. Install Python 3.12 from https://www.python.org/downloads/ and try again.'
    }
}

Write-Host 'Installing dependencies ...' -ForegroundColor Cyan
& $python -m pip install --upgrade pip
& $python -m pip install -r (Join-Path $root 'requirements.txt')

Write-Host ''
Write-Host 'Setup complete. Run .\start.ps1 or double-click KittenTTS.bat' -ForegroundColor Green
