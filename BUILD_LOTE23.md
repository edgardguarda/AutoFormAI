# Lote 23 — laboratório de builds

Status: Alpha, sem binários nativos. A entrega contém código e pipelines, não instaladores. Use dados fictícios.

## GitHub Actions (caminho recomendado)
1. Crie um repositório privado vazio no GitHub, com Actions habilitado. Não inclua cofres, tokens, documentos pessoais ou arquivos de pareamento.
2. Extraia o ZIP e envie **o conteúdo** da pasta AutoFormAI-lote23, incluindo a pasta oculta `.github`, à raiz do repositório. Preferencialmente use Git (comandos abaixo). Não envie .venv, dist, build, caches ou runners locais.
3. Em Actions, selecione Experimental native builds > Run workflow. O push também dispara a execução. Consulte os logs separados Windows e Android. Não considere um job falho como homologado.
4. Após sucesso, baixe windows-experimental e android-debug-experimental em Artifacts. O primeiro contém diretório completo PyInstaller (não separe o EXE de seus arquivos), instalador Inno e hashes; o segundo contém APK debug, hashes e pubspec.lock. Não são releases assinadas para distribuição pública.
5. Compare SHA-256 (`Get-FileHash -Algorithm SHA256 arquivo.exe` ou `sha256sum arquivo.apk`) com artifacts.json. O JSON não é assinatura digital nem prova de origem independente.
6. Teste em Windows limpo e aparelho Android de teste, com dados fictícios. O pipeline Windows prevê instalação silenciosa, inicialização Tk e desinstalação em runner descartável. Android prevê compilação e verificação de assinatura debug, não instalação em emulador.

```sh
git init
git add .
git commit -m "AutoForm AI lote 23"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git
git push -u origin main
```

## Windows local
Python 3.12.10 x64 com Tk, Inno Setup 6; `python` no PATH. Execute `distribution\BUILD_INSTALLER.cmd` na raiz. Se ISCC não encontrado, defina INNO_ISCC com caminho completo. Resultados esperados: `dist/AutoFormAI/AutoFormAI.exe` e `distribution/Output/AutoFormAI-Setup-1.23.0-alpha.exe`. Para OCR instale Tesseract por+eng; para navegador instale Chromium via `PREPARAR_NAVEGADOR.cmd`. Esses componentes não estão embutidos no instalador. O script smoke do instalador exige RUNNER_TEMP e deve ser utilizado somente em ambiente descartável.

## Android local
Flutter 3.29.3, Java 17, Android SDK plataforma 35 e build-tools 35.0.0, Python 3.12. Execute `python distribution/prepare_android.py` (ou `mobile\PREPARAR.cmd` no Windows) para criar runner e aplicar overlay Kotlin/manifesto/Gradle/temas. `--existing` reaplica overlay a runner compatível; não execute sobre projeto personalizado sem backup. Em seguida, no diretório mobile: `flutter pub get`, `flutter analyze`, `flutter test`, `flutter build apk --debug`. Verifique com `python distribution/verify_artifacts.py mobile/build/app/outputs/flutter-apk/app-debug.apk --output mobile/artifacts.json` a partir da raiz. Instalação manual em dispositivo de teste com adb: `adb install -r mobile/build/app/outputs/flutter-apk/app-debug.apk`. Sem suporte de release assinado. Em caso de falha de Gradle/plugin, examine log; não ignore verificações.

## Reprodutibilidade e limites
Versões diretas Python e Dart fixadas, parte das transitivas Python fixada, versões de Python/Flutter e Java principal selecionadas. Ainda não é build integralmente reproduzível: faltam hashes de wheels, lock completo por plataforma, pubspec.lock homologado, versões de actions por SHA e imagem imutável dos runners. Os scripts novos não foram executados em runners reais. O verificador de EXE/APK é estrutural e não valida autenticidade. Testes usam fixtures artificiais, não executáveis reais. Flutter/Android SDK e PyInstaller ausentes no Linux; o configurador parou com mensagem esperada e `python -m PyInstaller --version` falhou. Não há EXE/APK produzido. GitHub Actions não foi acionado nem foi criado repositório. A documentação anterior de configuração manual Android é histórica; este procedimento é o novo caminho experimental.

## Aceitação
- Windows: job verde, instalador real, smoke, teste de usuário limpo, preservação dos cofres após desinstalar e OCR/Chromium.
- Android: job verde, APK real, assinatura debug verificada, instalação, inicialização e testes de Keystore/biometria e interoperabilidade AFS.
- Distribuição: lock/hash completo, revisão CVE, assinatura release e verificação independente. Beta continua NO-GO.
