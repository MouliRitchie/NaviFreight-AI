@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe goto fail
.venv\Scripts\python.exe -m pip install notebook ipykernel
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m notebook notebooks\Traffic_Training.ipynb
exit /b
:fail
echo Run START_WINDOWS.bat first and check the internet.
pause
