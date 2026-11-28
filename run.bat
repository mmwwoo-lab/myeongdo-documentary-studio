@echo off
setlocal
cd /d "%~dp0"
title Myeongdo Documentary Studio V4
where py >nul 2>&1
if not errorlevel 1 (
  set "PY=py"
) else (
  where python >nul 2>&1
  if errorlevel 1 (
    echo ERROR: Python is not installed or not on PATH.
    pause
    exit /b 1
  )
  set "PY=python"
)
if not exist server.py goto missing
if not exist index.html goto missing
if not exist requirements.txt goto missing
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
  echo ERROR: Dependency installation failed.
  pause
  exit /b 1
)
echo Starting studio at http://127.0.0.1:8781/
start "" /min powershell.exe -NoProfile -Command "for ($i=0; $i -lt 30; $i++) { try { $r=Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8781/' -TimeoutSec 1; if ($r.StatusCode -eq 200 -and $r.Content -match 'V4.0') { Start-Process 'http://127.0.0.1:8781/'; exit } } catch {}; Start-Sleep -Seconds 1 }"
%PY% server.py
if errorlevel 1 echo ERROR: Server stopped. Check the message above and port 8781.
pause
exit /b
:missing
echo ERROR: Extract all project files into the same folder.
pause
exit /b 1
