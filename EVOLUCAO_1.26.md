# AutoForm AI 1.26 — evolução integrada (Alpha)

Base: `AutoFormAI-1.26-pre-build.zip` (141 arquivos, 224 testes na versão anterior). Nenhum lote novo e nenhuma publicação remota. Esta entrega incrementa a versão de referência, mas não a promove a Beta. Use somente dados fictícios.

## Implementações e evidências

| Área | Implementação | Validação |
|---|---|---|
| Perfil | Quatro preferências profissionais (modalidade, contrato, jornada, deslocamento); até 100 campos personalizados `custom_`, com origem, confirmação e histórico. Não entram no mapeamento padrão de formulários nem na sincronização seletiva. Uma exportação integral AFS continua contendo os fatos do perfil. | Testes locais; interface montada |
| Qualidade | Indicadores de campos faltantes/não confirmados, contatos e preferências antigos (180 dias para os campos definidos), certificado vencido ou a vencer em 30 dias, registros duplicados e divergências entre propostas documentais e fatos. | Testes locais, painel gráfico |
| Documentos | OCR de TIFF/imagens multipágina suportadas pelo Pillow, até 20 páginas e 20 milhões de pixels acumulados na imagem multipágina; texto limitado a 200 mil caracteres. DOCX com limite de 2000 entradas e rejeição de nomes internos repetidos; limite de expansão existente mantido. Classificação adicional por rótulos. | OCR Tesseract por+eng efetivo com TIFF sintético de duas páginas; teste simulado complementar |
| Importação | Preparação e extração em worker sem mutação do perfil; confirmação da integridade, orçamento de tamanho e deduplicação na gravação. Resultado não é aplicado se a sessão mudou ou a aba foi destruída. Processos OCR já iniciados podem terminar; não há garantia de apagamento de memória. | Teste de preparação e commit; montagem da interface. Fluxo de importação assíncrona pela interface ainda requer piloto. |
| Busca documental | Combinação de cosseno lexical e bônus de equivalência de nove grupos de vocabulário, inclusive alguns termos inglês-português. Mantém ID do documento/linha/deslocamento e marcador de trecho não verificado. Não é modelo neural nem tradutor. | Testes locais; benchmark |
| Semântica | Novos sinônimos de e-mail, telefone, cargo e competências. Bloqueio conservador de palavras associadas a terceiros em rótulo e contexto, inclusive para memória antiga. Revogação explícita da associação exata. | Testes unitários; continua baseado em regras |
| Navegação | Revalidação da sugestão atual antes do preenchimento local; mudança de fato ou associação exige nova análise. | Teste Chromium com alteração de perfil entre análise e aprovação |
| Carreira | Arquivamento rejeita texto/referências que não correspondam à geração atual, inclusive versões desatualizadas; saída gráfica de rascunho revalidada, histórico continua visualizável. Não é certificação independente da verdade. | Testes locais |
| Requisitos | Comparação de frases exatas com fatos profissionais confirmados e registros; equivalência lexical é indicação para revisão, não prova de proficiência. Não localizado não significa que o usuário não tem a competência. | Testes locais; central de qualidade |
| Vagas | Comparação textual de cidade e modalidade, com estado não informado; importação CSV por leitura regular limitada a 5 MB. Ranking existente preservado, sem inventar probabilidade de contratação. | Testes unitários e regressão |
| Produtividade | Comandos locais `revisar perfil`, `o que falta no meu perfil`, `documentos vencendo` (certificados cadastrados). | Testes locais |
| Usabilidade | Perfil de demonstração sem CPF, botão central de qualidade, fechamento das janelas registradas ao trocar/bloquear o cofre. | Smoke Tkinter real, 17 abas |
| Backups | Verificação autenticada de até 10 cópias recentes pela UI; nomes novos incluem microssegundos para evitar ordenação aleatória de backups feitos no mesmo segundo. | Regressão de falha e teste controlado |
| Android | Deduplicação de rascunhos, mensagem de limite/erro, tooltip do bloqueio e verificação da sessão antes do OCR. Teste Dart escrito. | Código apenas: Flutter/Dart ausentes; não compilado |
| Instalação | Verificação de versões exatas das 15 dependências de execução no script Windows e no inicializador. | 15/15 correspondências em Linux; execução Windows pendente |
| Diagnóstico | Mais ferramentas verificadas (Java, adb, Gradle, Git, gh, Ollama, pip-audit, ISCC). | Diagnóstico local executado |

## Falha encontrada na regressão

Uma execução de 239 testes falhou em `test_repeated_restore_and_conflict`: nomes de backups com resolução de segundos e sufixos aleatórios podiam ordenar versões de um mesmo segundo incorretamente. O relatório `TESTES_EVOLUCAO_FALHA.txt` foi preservado. A correção acrescenta microssegundos ao nome, mantendo a compatibilidade de leitura com o formato anterior. Cópias antigas com o mesmo segundo e relógios incorretos continuam potencialmente ambíguos. Não é uma garantia de ordenação distribuída ou contra manipulação de relógio.

## Resultado final local

- 243 testes Python executados em 36,178 s; zero falhas ou skips registrados. 19 testes acrescentados em relação à versão pré-build.
- Smoke gráfico Tkinter: 17 abas, navegação, indicadores, backup, recuperação, painel de qualidade, bloqueio e fechamento de janelas. Diálogos simulados.
- Verificação sintática Python e JavaScript, leitura YAML, preflight e 15 versões instaladas conferidas.
- Diagnóstico de integração Native Messaging real local e Chromium disponíveis. Nenhuma nova integração externa foi homologada.
- `pip check` falhou no ambiente compartilhado devido à incompatibilidade MoviePy/Pillow, fora dos requisitos diretos do projeto. Não é auditoria CVE; pip-audit ausente.
- Benchmark sintético após regressão: `BENCHMARK_EVOLUCAO.json`. Linux/Python 3.13.5, 43.654 bytes, 1.000 trechos. Medianas: abrir 95,86 ms, salvar 103,95 ms, backup/recuperação/verificação 288,31 ms, indexação 14,01 ms, pesquisa 2,53 ms. Pico de alocação Python no índice/pesquisa 773.610 bytes. Não é RSS total ou benchmark de Windows/Android. O índice ficou mais custoso que o histórico, e a pesquisa foi mais rápida nesta amostra; ambientes e cargas diferentes impedem inferir ganho causal.

## Decisões e lacunas

Não introduzi novas dependências nem reescrevi o aplicativo. A criptografia e o formato de cofre continuam os anteriores; não houve migração estrutural. Mantive o preenchimento web em exemplos locais, sem submissão automática, e o Android Autofill desativado. Sem tráfego externo novo.

Ainda não foram implementados ou concluídos: múltiplas identidades independentes, sincronização em rede e revogação de dispositivos, OCR neural/manuscrito/correção de perspectiva e análise de tabelas, pesquisa neural e modelos reais, escrita generativa livre verificada, recomendação semântica abrangente de vagas e busca externa, iframe/Shadow DOM homologados, formulários externos autorizados, voz, entrevistas simuladas avançadas, controle de custos e cancelamento efetivo de requisições externas, atualizações assinadas, retenção/exclusão segura, limpeza completa de temporários, interface nativa e acessibilidade NVDA/TalkBack.

Bloqueios externos: SDKs Flutter/Dart/Gradle/Android, Windows/PyInstaller/Inno Setup, Ollama, credenciais OpenAI e OAuth Google, APIs de vagas, pipelines GitHub e binários, auditoria CVE, ACL NTFS, Keystore, isolamento independente de rede, auditoria independente, assinatura de produção. Fixação de ações CI/CD por SHA e hashes de dependências transitivas não concluídas. A comparação de versões instaladas não comprova segurança nem reprodutibilidade total.

**GO apenas para experimentação local com dados sintéticos. NO-GO para Beta, dados reais e distribuição.**

## Como experimentar as novidades

Na tela inicial, escolha `Criar demonstração fictícia` e grave um cofre novo. Em `Início`, clique em `Revisão de qualidade e requisitos`. Use `Revisar perfil`, `Comparar requisitos` (uma frase por linha) e `Campo personalizado`. A aba Inteligência contém `Revogar associação`. A aba Documentos permite importar imagens de várias páginas, sempre sob os limites técnicos. O menu lateral contém `Verificar backups`; a verificação não restaura nem altera arquivos. Use o assistente de produtividade para consultar os novos comandos. O botão Salvar continua necessário para persistir alterações no cofre.

Os documentos e resultados anteriores permanecem históricos; este relatório prevalece para as novidades e estado atual.
