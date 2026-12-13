@echo off
cd /d "%~dp0.."
if not "%OS%"=="Windows_NT" exit /b 1
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --console --name AutoFormNative --paths . distribution\native_entry.py
