@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (set "PY=py -3") else (set "PY=python")
%PY% -c "import fitz" >nul 2>nul
if errorlevel 1 (
  echo PDF support missing. Run TEIS_Setup.bat first.
  pause
  exit /b 1
)
%PY% server.py
pause
