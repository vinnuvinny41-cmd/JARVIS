@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv
    if errorlevel 1 py -3.11 -m venv .venv
    if not exist ".venv\Scripts\python.exe" (
        python -c "import sys; sys.exit(sys.version_info[:2] not in [(3,11),(3,12)])" && python -m venv .venv
    )
)
if not exist ".venv\Scripts\python.exe" goto fail
".venv\Scripts\python.exe" -c "import sys; sys.exit(sys.version_info[:2] not in [(3,11),(3,12)])"
if errorlevel 1 (
    echo Existing .venv requires Python 3.11 or 3.12. Rename .venv and rerun setup.
    goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
".venv\Scripts\python.exe" jarvis_doctor.py
if errorlevel 1 goto fail
 echo Setup checks passed. Run start_windows.bat.
pause
exit /b 0
:fail
echo Setup or readiness checks failed. Read the messages above.
pause
exit /b 1
