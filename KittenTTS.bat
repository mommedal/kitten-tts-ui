@echo off
setlocal
set "ROOT=%~dp0"
set "URL=http://127.0.0.1:7860"

rem --- already running? just open the page ---------------------------------
powershell -NoProfile -Command "try { $r = Invoke-WebRequest -Uri '%URL%/' -UseBasicParsing -TimeoutSec 2; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }"
if not errorlevel 1 (
    start "" "%URL%"
    exit /b 0
)

rem --- start the server in its own (minimised) window ----------------------
start "KittenTTS server" /min powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%ROOT%start.ps1" %*

rem --- wait until it answers, then open the page ---------------------------
powershell -NoProfile -Command "for ($i = 0; $i -lt 240; $i++) { try { $r = Invoke-WebRequest -Uri '%URL%/' -UseBasicParsing -TimeoutSec 2; if ($r.StatusCode -eq 200) { break } } catch {}; Start-Sleep -Milliseconds 500 }; Start-Process '%URL%'"
endlocal
