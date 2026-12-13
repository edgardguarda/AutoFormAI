# Atualização contextual 1.26

`PREPARAR_NAVEGADOR.cmd` na raiz prepara Chromium no modo fonte Windows após INICIAR.cmd, com autorização de download. Override opcional AUTOFORM_CHROMIUM com caminho absoluto de executável local compatível. O smoke instalado já definido no pipeline chama um ponto de entrada ampliado para cofre sintético, 17 abas, exemplos, PDF/DOCX, backup e recuperação; por enquanto foi executado apenas na fonte Linux. Sem EXE/APK, pipeline remoto ou assinatura.

# Distribuição experimental 1.26.0-alpha — revisão corretiva

Windows x64: Python 3.12 com Tcl/Tk e Inno Setup 6. `BUILD_INSTALLER.cmd` chama o empacotamento PyInstaller e retorna explicitamente à pasta distribution antes de compilar com Inno Setup. Aceita `INNO_ISCC` apontando para ISCC.exe. O executável onedir precisa da pasta completa. Chromium Playwright e Tesseract por+eng não estão incluídos; o OCR é opcional e sua ausência é registrada como teste ignorado, não como aprovado. O smoke do instalador só deve ser executado em runner descartável. Não há EXE compilado nem assinatura digital.

Android: da raiz, `python distribution/prepare_android.py`, depois `cd mobile`, `flutter pub get`, `flutter analyze --no-fatal-infos`, `flutter test`, `flutter build apk --debug`. O overlay é automático; veja mobile/CONFIGURACAO.md. Não há APK compilado nem homologação nativa.

CI: `.github/workflows/build.yml`, acionamento manual, jobs separados e artefatos experimentais. Ações ainda referenciadas por tags; lock transitivo e hashes de dependências ainda pendentes. Não houve execução remota.

A evolução integrada inclui `check_environment.py`, chamado pelo inicializador e build Windows. Compara versões de `requirements-runtime.txt` com os metadados instalados. Não é auditoria de vulnerabilidades. O Windows ainda não foi compilado. A etapa de smoke GUI passa a verificar também o fechamento da central de qualidade no bloqueio do cofre.
