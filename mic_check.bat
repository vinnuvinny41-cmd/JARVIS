@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 echo Run setup_windows.bat first.
 pause
 exit /b 1
)
.venv\Scripts\python.exe -X utf8 jarvis_mic_check.py %*
set "result=%errorlevel%"
pause
exit /b %result%
