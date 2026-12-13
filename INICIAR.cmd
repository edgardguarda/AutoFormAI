@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3 -m venv .venv
  if errorlevel 1 goto erro
)
.venv\Scripts\python.exe -c "import hashlib,pathlib; p=pathlib.Path('.venv/requirements.sha256'); assert p.exists() and p.read_text()==hashlib.sha256(pathlib.Path('distribution/requirements-runtime.txt').read_bytes()).hexdigest()" 2>nul
if errorlevel 1 (
  .venv\Scripts\python.exe -m pip install -r distribution/requirements-runtime.txt
  if errorlevel 1 goto erro
  .venv\Scripts\python.exe -m pip check || goto erro
  .venv\Scripts\python.exe -c "import hashlib,pathlib; pathlib.Path('.venv/requirements.sha256').write_text(hashlib.sha256(pathlib.Path('distribution/requirements-runtime.txt').read_bytes()).hexdigest())" || goto erro
)
.venv\Scripts\python.exe distribution/check_environment.py >nul
if errorlevel 1 goto erro
.venv\Scripts\python.exe -m autoform.gui
if errorlevel 1 goto erro
exit /b 0
:erro
echo Falha. Verifique Python 3.12 (recomendado) e acesso a internet para instalar dependencias.
pause
exit /b 1
