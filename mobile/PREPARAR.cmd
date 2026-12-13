@echo off
cd /d "%~dp0.."
python distribution\prepare_android.py %* || exit /b 1
cd mobile
call flutter pub get || exit /b 1
