# AutoForm AI — Lote 18 | Windows 1.8.0 Alpha

## Instalação a partir do código-fonte
1. Instale Python 3.11 ou superior, com Tk e o launcher py, de uma fonte confiável.
2. Extraia o ZIP em uma pasta sob seu usuário. Não execute como administrador.
3. Execute INICIAR.cmd. A primeira execução instala dependências em .venv e precisa de internet. O hash do requirements evita repetir a instalação quando o arquivo não muda; não é uma verificação criptográfica das dependências baixadas. Se o ambiente estiver danificado, renomeie .venv e execute novamente.
4. Crie um cofre fictício (.afa), senha com pelo menos 12 caracteres. A pasta sugerida é %LOCALAPPDATA%\AutoFormAI\data. Escolher outra pasta é permitido. O código não configura ACL Windows: verifique as permissões e use disco local NTFS. Não use dados reais.
5. Para OCR, instale Tesseract com por e eng, em PATH ou AUTOFORM_TESSERACT. Consulte https://tesseract-ocr.github.io/tessdoc/Installation.html. Para o formulário de teste, execute PREPARAR_NAVEGADOR.cmd e autorize o download do Chromium. Não é necessário servidor HTTP.
6. F1 abre diagnóstico, inclusive presença de idiomas e do executável Chromium do Playwright. A verificação de existência não comprova que o navegador inicializa. O Chromium do sistema foi usado nos testes Linux.

## Uso
Painel inicial: contagem de campos confirmados e registros; atalhos para Documentos, Carreira IA, Empregos, Produtividade e Web. Seletor de módulos à esquerda. Ctrl+S salva; Ctrl+L bloqueia; Ctrl+O abre; F1 diagnostica. O formulário web continua restrito aos exemplos embutidos. Não transmite dados automaticamente a sites reais.

Backup: abra cofre, clique Backup versionado, salve alterações se solicitado e selecione pasta de destino. O arquivo é autenticado, criptografado e não sobrescreve outro. Recuperar backup: selecione pasta, novo arquivo de destino e senha, confirme. Abra o arquivo recuperado separadamente; o original permanece intacto. Guarde senha e backup separados. Não há recuperação de senha perdida. Exportações PDF/DOCX/TXT/JSON não são criptografadas.

## Compilar Windows
Em Windows x64, com Python e Inno Setup 6: `distribution\BUILD_WINDOWS.cmd` ou `distribution\BUILD_INSTALLER.cmd`. O primeiro cria dist\AutoFormAI\AutoFormAI.exe; o segundo invoca Inno Setup para gerar distribution\Output\AutoFormAI-Setup-1.8.0-alpha.exe. São caminhos esperados, não artefatos já gerados. O empacotamento inclui os HTML de teste e metadados necessários ao diagnóstico. O instalador foi configurado para instalar por usuário, sem elevação. Tesseract e Chromium são separados. Nenhum binário assinado ou compilado neste ambiente Linux.

## Verificações executadas
171 testes Python em Linux, 0 falhas (27,698 s). Smoke GUI real sob Xvfb com diálogos simulados: 17 abas, seleção de módulo, indicador do perfil, backup autenticado, recuperação e bloqueio. Sintaxe Python e JavaScript verificada. Tesseract disponível com por+eng; Chromium gerenciado pelo Playwright ausente no ambiente, Chromium do sistema usado nos testes. PyInstaller, Wine, PowerShell e Inno Setup ausentes. Os scripts .cmd e .iss não foram executados.

## Critérios de aceitação ainda pendentes
- Windows limpo x64: construir, instalar e abrir EXE sem Python pré-instalado; verificar todos os recursos e exemplos, dependências OCR/Chromium e desinstalação sem excluir cofres.
- Verificar ACL e proteção efetiva do diretório de dados e temporários em NTFS, hard links, locks e concorrência real.
- Auditar CVEs e licenças; fixar dependências e hashes por plataforma; assinar binários e verificar integridade.
- Medir tempo de abertura, memória, OCR, IA e responsividade; não há benchmark comparativo nesta entrega.
- Testar DPI, resolução pequena, leitor de tela e navegação por teclado; a interface Tk é provisória, não uma migração integral a Flutter.
- Realizar auditoria independente e testes de isolamento antes de usar dados pessoais ou reativar navegação externa.
- Android continua experimental, não compilado; demais bloqueadores do Lote 17 permanecem.

## Decisões
Manter Tkinter e motores existentes, sem substituir o aplicativo por uma interface Flutter incompleta. Provisionamento explícito de Chromium, sem download oculto. Diagnóstico assíncrono apenas nesta janela; backups e OCR podem bloquear a interface temporariamente. Dados ficam separados da pasta sugerida de instalação. ACL Windows e instaladores nativos não são considerados concluídos.
