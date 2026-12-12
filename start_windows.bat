@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 echo Run setup_windows.bat first.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" jarvis_doctor.py
if errorlevel 1 (
 pause
 exit /b 1
)
".venv\Scripts\python.exe" jarvis_desktop.py
set "result=%errorlevel%"
if not "%result%"=="0" pause
exit /b %result%
