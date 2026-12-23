@echo off
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py -3) || (set PY=python)
if not exist ".venv\Scripts\python.exe" %PY% -m venv .venv
if not exist ".venv\Scripts\python.exe" (
  echo Python was not found. Install it from python.org and tick "Add python.exe to PATH".
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m pip install -q -r requirements.txt || goto fail
".venv\Scripts\python.exe" pipeline.py || goto fail
pause
exit /b 0
:fail
echo.
echo Something failed. Copy the error above and send it for help.
pause
exit /b 1
