@echo off
cd /d "%~dp0..\mobile"
where flutter >nul 2>nul || exit /b 1
if not exist android (echo Execute PREPARAR.cmd e configure Android conforme CONFIGURACAO.md. & exit /b 1)
call flutter pub get || exit /b 1
call flutter analyze --no-fatal-infos || exit /b 1
call flutter test || exit /b 1
call flutter build apk --debug || exit /b 1
python ..\distribution\verify_artifacts.py build\app\outputs\flutter-apk\app-debug.apk --output artifacts.json || exit /b 1
echo APK experimental: build\app\outputs\flutter-apk\app-debug.apk
