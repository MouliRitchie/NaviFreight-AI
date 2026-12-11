@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe goto fail
set /p "source=Path to full updated PortWatch CSV (no quotes): "
if not exist "%source%" goto fail
.venv\Scripts\python.exe run_training.py "%source%"
if errorlevel 1 goto fail
echo Updated outputs. Keep this source CSV for reproducibility.
pause
exit /b 0
:fail
echo Update failed. Check input, environment and backup.
pause
exit /b 1
