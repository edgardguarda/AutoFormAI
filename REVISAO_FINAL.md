# AutoForm AI 1.26.0 Alpha — revisão corretiva final

## Escopo e resultado
Revisão do código cumulativo do Lote 26 e das alterações iniciadas na revisão anterior. Não é novo lote nem auditoria independente. Requisitos reconstruídos a partir do manual, matriz funcional e histórico disponíveis; não foi realizada inspeção exaustiva de cada linha.

- 220 testes da revisão inicial passaram em 42,667 s. Após reforçar preflight e tratamento do OCR opcional, 222 testes passaram em 36,367 s, sem skips em Linux. Registro: TESTES.txt.
- Smoke Tk real (Xvfb): 17 abas, navegação, indicadores, backup, recuperação e bloqueio. Diálogos simulados; arquivos reais sintéticos. GUI_TESTE.txt.
- Python compileall, node --check extension/popup.js, leitura YAML e manifesto JSON: OK. Preflight final: OK.
- Native Messaging: protocolo real em processo local, somente metadados; Chrome/Edge completos não homologados. DIAGNOSTICO_REVISAO.json.
- Os 15 pacotes fixados em requirements-runtime.txt correspondem às versões instaladas; pip check aponta conflito MoviePy/Pillow no ambiente compartilhado. MoviePy não é dependência do projeto. Ambiente limpo não validado.
- Benchmarks anteriores preservados como registro histórico, não repetidos nesta revisão.

## Correções
Runner Android gerado isoladamente, cópia apenas de android/, AppCompat explícito, verificações adicionais de sessão e versão AFS. Ajuste Windows no byte-range lock; teste OCR com fonte embutida e skip explícito quando Tesseract por+eng faltar (não ocorreu em Linux). Inicializador usa dependências fixadas. Preflight rejeita nomes de cofres, credenciais, temporários e links; não é scanner de segredos. Corrigido diretório de trabalho do BUILD_INSTALLER.cmd após chamada de BUILD_WINDOWS.cmd. SMOKE_INSTALL.ps1 verifica ambiente GitHub Actions antes de iniciar; workflow inclui smoke gráfico. Scripts e documentação Android alinhados. As últimas alterações exclusivamente CMD/PowerShell/documentação não são exercitadas pela suíte Python.

## Bloqueios comprovados e critérios de saída
| Bloqueio | Evidência | Aceitação |
|---|---|---|
| EXE/Setup | Linux, PyInstaller ausente | Build Windows, instalar, iniciar, desinstalar e preservar cofre |
| APK | Flutter/Dart/Gradle/ADB ausentes; preparador interrompido | flutter analyze/test/build e teste real de Keystore, biometria, OCR e recuperação |
| Pipeline | git ls-remote falhou por DNS; nenhuma execução remota | Logs de ambos os jobs e artefatos reais |
| CVE | pip-audit ausente e índice indisponível | Auditoria atualizada sem vulnerabilidades altas/críticas não mitigadas |
| Cadeia de fornecimento | ações ainda por tags, lock/hash transitivo incompleto | SHAs verificados, locks, hashes e inventário SBOM |
| Segurança | testes POSIX não homologam ACL NTFS nem Android | testes nativos, isolamento instrumentado de rede, temporários e auditoria independente |
| IA/Google/empregos | ausência de modelos/credenciais/conectividade | consultas reais autorizadas, dados sintéticos e validação de resultados |
| Sincronização | Python testado, Dart não executado | ciclo PC–Android–PC efetivo |
| Acessibilidade e estabilidade | smoke local limitado | NVDA/TalkBack, testes prolongados e memória integral |
| Recursos incompletos | matriz funcional preservada | concluir requisitos ou delimitar escopo de uma Beta futura |

Documentação pública consultada: https://pub.dev/packages/google_mlkit_text_recognition/versions/0.15.0 (compileSdk 35), https://pub.dev/packages/share_plus/versions/10.1.4 (Java 17, Gradle e SDK), https://docs.github.com/en/actions/reference/security/secure-use (pin por SHA). Compatibilidade documental não substitui compilação.

**Decisão: GO apenas para experimentação local com dados fictícios e tentativa de build controlada; NO-GO para Beta e dados pessoais reais.** Sem novos lotes. Navegação automatizada externa e Autofill permanecem bloqueados. Nenhum instalador real foi produzido. A matriz e documentação histórica não devem ser confundidas com novas evidências de homologação.
