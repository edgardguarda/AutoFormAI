# Atualização contextual — evidências adicionais

| Recurso | Situação | Limite |
|---|---|---|
| Shadow DOM aberto e iframe srcdoc isolado | Chromium local testado | Apenas exemplos controlados |
| Credenciais/terceiros/contexto empresarial | Regras testadas | Não é detecção universal |
| RAG: integridade textual | Testado | Não certifica veracidade |
| DOCX: ordem de blocos; orçamento OCR | Testado | Sem interpretação avançada de tabelas |
| Termos profissionais e filtros de vagas | Testado local | Não é ATS real |
| Revogação de pareamento | Motor Python testado | Local, persistência ao salvar, sem wipe |
| Validação AFS1 Dart | Código/testes escritos | Flutter indisponível |
| Smoke de entrada | Fonte Linux testada | EXE pendente |

Veja ATUALIZACAO_1.26.md para o relatório vigente; os gates externos continuam pendentes.

# Matriz consolidada de requisitos (Lotes 01–26)

| Área | Estado | Limitação |
|---|---|---|
| Cadastro pessoal universal, profissional, múltiplos registros | Python testado | Catálogo não exaustivo |
| Cofre AES-GCM, concorrência, revisões | Python testado | ACL Windows e auditoria pendentes |
| Backup versionado, recuperação, migração | Python testado | Sem SQLCipher, interrupção antes da publicação testada; outras etapas e rollback pendentes |
| PDF, DOCX, TXT, imagem, OCR | Testado localmente | Precisão real e documentos hostis não homologados |
| Extração estruturada e divergências | Regras testadas | Revisão humana obrigatória |
| Semântica, formatos, máscaras, listas, datas | Testes locais | Generalização pendente |
| Aprendizado por correção e memória de site | Implementado/testado localmente | Autorreparo assistido |
| IA offline, evidências, adaptação de tamanho | Testado | Redação generativa livre pendente |
| Ollama, OpenAI, embeddings | Simulação | Modelo real pendente |
| RAG documental, referências, cache | Testado localmente | Recuperação lexical inicial |
| Currículos, cartas, mensagens, resumos, PDF/DOCX/TXT | Testado | ATS comercial não homologado |
| Formulários dinâmicos, etapas, calendários, anexos | Chromium local | Nenhuma automação externa homologada |
| Permissões, bloqueios web | Testado localmente | Sandbox SO e tráfego instrumentado pendentes |
| Extensão Chrome/Edge, Native Messaging | Protocolo testado | Processo Python real testado; registro e execução Windows pendentes; só metadados |
| Busca, importação CSV, ranking, filtros | Testado localmente | Busca universal não implementada |
| Greenhouse, Lever, Ashby | Simulação | API real pendente |
| LinkedIn, Indeed, outros | Assistência manual/catálogo | Sem autorização de automação presumida |
| Candidaturas, entrevistas, tarefas, relatórios | Testado localmente | Sem submissão automática |
| Fraudes, propostas e preparação profissional | Regras testadas | Não certifica fraude ou salário líquido |
| Google Gmail, Drive, Agenda | Leitura simulada | OAuth real, conteúdo e escrita pendentes |
| Comandos, painel, lembretes | Código local/testes | Vocabulário fixo; sem notificações fechadas |
| Threads e cache | Parcial | Benchmark sintético local medido; cancelamento e medição nativa pendentes |
| Desktop Tkinter | Linux | Windows e Flutter desktop não homologados |
| Android Flutter/Kotlin, Keystore, biometria | Código não compilado | Dispositivo real pendente |
| OCR mobile, currículo, vaga, rascunhos | Código não compilado | Testes Dart pendentes |
| Autofill, Share Intent | Estrutura/pendente | Sem preenchimento externo ou recebimento completo |
| AFS, pareamento e mesclagem seletiva | Python testado | Interop Dart, identidade e rede pendentes |
| Distribuição, diagnóstico, acessibilidade | Scripts e diagnóstico local | Binários, assinatura, leitores de tela pendentes |
| CI/CD e verificação de artefatos | Scripts e testes estruturais | Execução real pendente |
| Diagnóstico de integrações | Host local real; APIs externas bloqueadas | Credenciais, rede e ferramentas necessárias |
| Estabilidade e desempenho | 220 testes; benchmark sintético e ciclos de backup | Sessão longa, RSS, energia, dispositivos reais pendentes |

A matriz de plataformas individualizadas está em COMPATIBILIDADE.csv. Os estados são baseados no código e testes cumulativos disponíveis; não equivalem a certificação.

## Incrementos da evolução integrada
| Recurso | Estado |
|---|---|
| Campos personalizados e preferências | Teste Python |
| Pendências, divergências e vencimento | Teste Python e montagem do painel |
| OCR multipágina | Tesseract com TIFF sintético |
| Importação em worker | Núcleo testado; piloto GUI pendente |
| Pesquisa lexical com equivalências | Testada; não neural |
| Revogação e bloqueio de campos de terceiros | Testados |
| Revalidação do preenchimento local | Chromium testado |
| Auditoria de arquivamento profissional | Testada |
| Comparação de requisitos e preferências | Testada; não ATS comercial |
| Verificação de backups e nomes com microssegundos | Testada |
| Android: deduplicação e sessão | Código não compilado |
| Checagem de versões | 15/15 no ambiente Linux; build Windows pendente |

243 testes Python aprovados. Ver `EVOLUCAO_1.26.md` para detalhes e pendências. NO-GO Beta.
