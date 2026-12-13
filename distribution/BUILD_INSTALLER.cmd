@echo off
setlocal
cd /d "%~dp0"
call "%~dp0BUILD_WINDOWS.cmd" || exit /b 1
cd /d "%~dp0" || exit /b 1
if defined INNO_ISCC goto compile
set "INNO_ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%INNO_ISCC%" set "INNO_ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
:compile
if not exist "%INNO_ISCC%" (echo Instale Inno Setup 6 ou configure INNO_ISCC. & exit /b 1)
"%INNO_ISCC%" AutoFormAI.iss || exit /b 1
..\.venv\Scripts\python.exe verify_artifacts.py ..\dist\AutoFormAI\AutoFormAI.exe Output\AutoFormAI-Setup-1.26.0-alpha.exe --output Output\artifacts.json || exit /b 1
echo Instalador experimental sem assinatura em distribution\Output.
