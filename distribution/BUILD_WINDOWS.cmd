@echo off
setlocal
cd /d "%~dp0.."
if not "%OS%"=="Windows_NT" exit /b 1
if not exist .venv\Scripts\python.exe (python -m venv .venv || exit /b 1)
.venv\Scripts\python.exe -m pip install -r distribution/requirements-build.txt || exit /b 1
.venv\Scripts\python.exe -m pip check || exit /b 1
.venv\Scripts\python.exe distribution/check_environment.py || exit /b 1
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onedir --windowed --name AutoFormAI --paths . --add-data "examples;examples" --copy-metadata cryptography --copy-metadata PyMuPDF --copy-metadata python-docx --copy-metadata Pillow --copy-metadata pytesseract --copy-metadata reportlab --copy-metadata playwright --collect-all playwright --collect-all pymupdf --collect-all reportlab distribution\desktop_entry.py || exit /b 1
echo Build em dist\AutoFormAI. Teste antes de distribuir.
