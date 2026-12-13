# Revisão pré-compilação — AutoForm AI 1.26.0 Alpha

Base: ZIP revisado de 139 arquivos, SHA-256 fb304628dfb9310922dfc2622f6cee8aa135d5712c76b2ee8489d7bd5dee1c70, CRC sem erros.

## Correções
- Leituras UTF-8 explícitas em quatro módulos de testes; PYTHONUTF8 no CI, reduzindo divergência de codificação Windows.
- Preflight não percorre diretórios gerados, detecta links simbólicos inclusive com nomes de diretórios excluídos e não lê código através de links simbólicos finais. Não é scanner de segredos nem garantia contra corridas.
- Etapa Android usa shell com interrupção explícita em caso de falha.
- Dois testes novos de preflight: link simbólico com nome excluído e diretórios gerados.

## Evidências desta rodada
- Primeira regressão interrompida pelo limite da ferramenta, sem resultado final; log TESTES_INTERROMPIDOS.txt preservado.
- Segunda regressão completa: 224 testes, 37.158 s, OK, sem ignorados. TESTES.txt contém a execução.
- Smoke gráfico real em Linux com 17 abas, navegação, indicador, backup, recuperação e bloqueio: OK. Diálogos simulados.
- Sintaxe Python e popup.js, leitura YAML e preflight: OK.
- Ensaio local git init e git add: workflow e arquivos essenciais presentes; nenhum arquivo com extensão .afa/.afs/.afk/.apk/.exe/.zip/.jks/.keystore no índice. Não houve publicação nem varredura integral de segredos.
- 15 versões de dependências runtime correspondem ao ambiente Python 3.13; não demonstra resolução em Python 3.12 Windows. pip check detecta MoviePy/Pillow no ambiente compartilhado, MoviePy não é requisito do projeto.
- Native Messaging: processo real local, metadata_only. Chromium disponível.
- Flutter, Dart, Gradle, ADB, Ollama, gh, PyInstaller e pip-audit indisponíveis; preparador Android interrompeu com Flutter SDK não encontrado. Consulta pip index não obteve distribuição; não foi possível validar repositório de pacotes ou CVEs.

## Pendências e limites
NO-GO Beta. Nenhum binário Windows ou Android produzido; nenhum workflow executado remotamente. Ações por tags, hashes e locks transitivos incompletos, CVEs, ACL Windows, Keystore Android, testes de rede independentes, acessibilidade e provedores reais continuam pendentes. Não houve auditoria integral de cada linha nem nova implementação de Autofill ou sincronização automática. Dados fictícios apenas. A próxima validação útil é uma compilação real em ambientes nativos ou CI autorizado. Não foi criado novo lote.
