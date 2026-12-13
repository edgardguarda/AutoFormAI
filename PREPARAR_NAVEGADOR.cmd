@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Execute INICIAR.cmd primeiro para preparar o ambiente Python.
  exit /b 1
)
echo Esta operacao baixa o Chromium gerenciado pelo Playwright.
choice /C SN /M "Autoriza o download"
if errorlevel 2 exit /b 1
.venv\Scripts\python.exe -m playwright install chromium || exit /b 1
.venv\Scripts\python.exe -c "from autoform.desktop import browser_status; raise SystemExit(0 if browser_status() else 1)" || exit /b 1
echo Navegador localizado. Ainda requer teste de funcionamento.
