# Atualização vigente

Leia ATUALIZACAO_1.26.md. Na aba Web, opção 3 do exemplo integrado testa Shadow DOM e iframe isolado. Em Empregos, escolha situação e equivalências opcionais. Em IA avançada, pesquisa documental apresenta integridade textual, não veracidade. Para revogar um pareamento, use o botão lateral Revogar pareamento, selecione o ticket protegido pela senha do cofre e salve; veja os limites no relatório. Para instalar Chromium em modo fonte Windows, execute PREPARAR_NAVEGADOR.cmd após INICIAR.cmd. Nenhuma automação externa ou instalação nativa foi homologada.

# AutoForm AI 1.26.0 Alpha — Manual consolidado

**Somente dados fictícios.** Esta versão não é Beta: automação externa bloqueada, aplicativos nativos não homologados.

## Instalação e diagnóstico
Windows: Python 3.11+, extraia o ZIP em pasta gravável, execute INICIAR.cmd. Execute DIAGNOSTICO.cmd para conferir dependências. Para OCR instale Tesseract e os idiomas por/eng; para testes web instale Chromium com `.venv\Scripts\python.exe -m playwright install chromium`. Linux: `python -m venv .venv`, `.venv/bin/python -m pip install -r requirements.txt`, `.venv/bin/python -m autoform.gui`. Tkinter e Tesseract podem exigir pacotes do sistema.

## Fluxo de trabalho
1. Crie cofre .afa novo com senha de pelo menos 12 caracteres. Guarde a senha separadamente; não há recuperação de senha. Abra um cofre existente para continuar. Ctrl+S salva, Ctrl+L bloqueia (com confirmação se houver mudanças).
2. Nas abas de identificação, contato e carreira, edite fatos com origem e confirmação. Cadastre experiências, formação e certificados. Não confirme dados duvidosos.
3. Documentos: importe PDF, DOCX, TXT ou imagens; revise OCR e conflitos antes de incorporar. Limites experimentais de tamanho e páginas; preserve os originais. Exportações comuns ficam em texto claro.
4. Simulador e Inteligência: informe pergunta, contexto e restrições; confirme associações. IA avançada: modo local padrão; provedores opcionais Ollama/OpenAI não homologados. Não forneça dados reais nem tokens pessoais nesta versão. A IA seleciona evidências; não é redator generativo livre.
5. Carreira IA: informe vaga, cargo, empresa; gere currículo, carta, mensagem ou resumo, revise e exporte PDF/DOCX/TXT. Compatibilidade lexical não é chance de contratação.
6. Web: use exclusivamente o formulário interno de teste. Revise cada ação, inclusive anexos; nenhuma submissão automática. Sites: compare mapas estruturais, revise sugestões de recuperação. Extensão local experimental na pasta extension.
7. Empregos: importe examples/vagas.csv ou cadastre oportunidades fictícias. Filtre, compare e prepare documentos. Registre candidaturas, entrevistas e tarefas manualmente. Conectores Greenhouse, Lever e Ashby exigem identificação da empresa e consentimento; não homologados.
8. Produtividade: comandos predefinidos, relatórios, lembretes enquanto aberto, preparação de entrevistas e comparação mensal de propostas. Consultas Google somente leitura, token temporário ou OAuth desktop experimental (Client ID/secret do Google Cloud, escopo único, navegador do sistema); não homologadas. Não use credenciais pessoais. Indicador no painel atualizado a cada minuto enquanto aberto.
9. Backup: feche outras sessões; execute `python -m autoform.backup perfil.afa backups --mode version`; restaure com `python -m autoform.backup backups recuperado.afa --mode recover`. Nunca sobrescreva o cofre original. Teste a recuperação.
10. Android: consulte MOBILE_LOTE21.md e mobile/CONFIGURACAO.md. Transferência AFS manual, seletiva; alterações móveis viram rascunhos. Não há APK compilado. Não confunda pareamento por arquivo com autenticação física do dispositivo.

## Distribuição e suporte
Consulte distribution/README.md. Scripts são preparatórios, não instaladores binários. Execute `python -m unittest discover -s tests -v` para regressão. Consulte TESTES.txt, AUDITORIA_LOTE26.md, MATRIZ_FUNCIONAL.md e CHECKLIST_DISTRIBUICAO.md. Não habilite navegação externa nem use dados reais antes da homologação.

## Documentação complementar
README.md preserva a evolução histórica e instruções detalhadas por lote. Em caso de conflito, este manual e a auditoria Lote 26 prevalecem sobre descrições antigas. Consulte também IA_LOTE12.md, INTEGRACAO_LOTE13.md, MOBILE_LOTE14.md, PRODUTIVIDADE_LOTE15.md e SEGURANCA_LOTE11.md.

## Recursos dos lotes posteriores
- F1 abre diagnóstico; Ctrl+O abre cofre; Ctrl+Tab alterna abas. Central inicial inclui backup e recuperação gráfica (Lote 18).
- RAG documental local, referências e estilos clássico/compacto: IA_LOTE20.md.
- Extensão e host nativo somente metadados: INTEGRACAO_LOTE19.md.
- Migração recriptografada e escrita atômica: SEGURANCA_LOTE17.md.
- Sincronização seletiva por ticket e assistente móvel: MOBILE_LOTE21.md.
- OAuth: configure aplicativo desktop em Google Cloud, habilite API correspondente e usuário de teste; escolha Google OAuth na aba Produtividade. Não use conta pessoal nesta Alpha. Escopo Gmail/Drive/Agenda somente leitura. Sem refresh/revogação integrados.
- Distribuição: BUILD_INSTALLER.cmd no Windows; BUILD_ANDROID.cmd após preparar runner Flutter. Nenhum EXE/APK incluso.

## Consolidação 26
Consulte PLANO_OPERACIONAL.md antes de executar o pipeline. Execute `python -m autoform.integration_probe local` e `python -m distribution.benchmark26` na raiz. Os resultados locais estão em BENCHMARK.json e DIAGNOSTICO_LOTE26.json. Para Windows, use BUILD_INSTALLER.cmd após instalar Python e Inno Setup; no Android, execute `python distribution/prepare_android.py` antes de BUILD_ANDROID.cmd. O workflow manual em .github/workflows/build.yml requer repositório privado e runners reais. Não há binários neste ZIP. Não use dados reais.

## Complemento — evolução integrada
Na tela inicial, a opção `Criar demonstração fictícia` cria um cofre de teste com dados de exemplo. No painel Início, `Revisão de qualidade e requisitos` permite examinar pendências, vencimentos, divergências e inserir campos personalizados com confirmação. A análise de requisitos aceita uma frase por linha e não comprova proficiência. A aba Inteligência permite revogar a associação exata de um site. Documentos aceita imagens multipágina dentro dos limites indicados. A importação usa worker; não fecha a sessão nem confirma dados por si só. `Verificar backups` autentica até dez cópias sem restaurá-las. Ver `EVOLUCAO_1.26.md`. Todos os recursos novos continuam destinados a dados fictícios.
