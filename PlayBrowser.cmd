@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" py -3.12 -m venv .venv
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -c "import importlib.util,sys; sys.exit(importlib.util.find_spec('pygbag') is None)" 
if errorlevel 1 ".venv\Scripts\python.exe" -m pip install "pygbag>=0.9,<1"
if errorlevel 1 goto failed
echo Open http://localhost:8000 when the server is ready. Press Ctrl+C to stop.
".venv\Scripts\python.exe" tools\build_web.py --serve
if not errorlevel 1 exit /b 0
:failed
echo Browser launch failed. Check Python 3.12 and internet connectivity above.
pause
exit /b 1
