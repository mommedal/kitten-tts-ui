# Launch the KittenTTS 2 web UI on http://127.0.0.1:7860
# The virtual environment and model weights live in this project folder (see README.md).
#
#   .\start.ps1              -> starts with the fast Mini model (default)
#   .\start.ps1 -Model full  -> starts with the 1.7B model selected instead
#   .\start.ps1 -Port 7861   -> use another port
#
# Either way the model radio button inside the UI lets you switch at any time;
# the 1.7B model is only loaded the first time you select it.
param(
    [ValidateSet('full', 'mini')]
    [string]$Model = 'mini',
    [int]$Port = 7860
)
$ErrorActionPreference = 'Stop'

$root = $PSScriptRoot
$env:HF_HOME = Join-Path $root 'cache\huggingface'
$env:TORCH_HOME = Join-Path $root 'cache\torch'
$env:HF_HUB_DISABLE_SYMLINKS_WARNING = '1'
$env:PYTHONUNBUFFERED = '1'

Write-Host 'Starting KittenTTS 2 ...' -ForegroundColor Cyan
Write-Host "Model: $Model   URL: http://127.0.0.1:$Port"
Write-Host 'The first model load takes a few seconds (Mini) to ~20-60 s (1.7B). Ctrl+C stops the server.'
Write-Host ''

& (Join-Path $root '.venv\Scripts\python.exe') (Join-Path $root 'app.py') `
    --model $Model --host 127.0.0.1 --port $Port
