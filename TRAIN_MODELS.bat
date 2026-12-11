@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Run START_WINDOWS.bat once to set up the environment. Stop the server before training.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe run_training.py
if errorlevel 1 goto fail
echo Training completed. See models, data, results and graphs.
pause
exit /b 0
:fail
echo Training failed. Read the error above. Restore your project backup if needed.
pause
exit /b 1
