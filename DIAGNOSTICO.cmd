@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Execute INICIAR.cmd primeiro. & exit /b 1)
.venv\Scripts\python.exe -m autoform.doctor
pause
