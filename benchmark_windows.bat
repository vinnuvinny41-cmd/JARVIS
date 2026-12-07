@echo off
setlocal
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
if not exist ".venv\Scripts\python.exe" (
 echo Run setup_windows.bat first.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" jarvis_benchmark.py --repeat 2 > benchmark_results.jsonl
set "RC=%ERRORLEVEL%"
echo Results saved to benchmark_results.jsonl. Exit code: %RC%
pause
exit /b %RC%
