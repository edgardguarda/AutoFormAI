# AutoForm AI 1.26 Alpha — Atualização contextual

**Somente dados fictícios; NO-GO Beta.** Veja ATUALIZACAO_1.26.md e TESTES_ATUALIZACAO.txt (276 testes Python aprovados em Linux). Nenhum EXE/APK. Instruções anteriores são históricas.

# AutoForm AI 1.26 Alpha — Consolidação

**Somente dados fictícios; NO-GO Beta.** Leia CONSOLIDACAO_1.26.md e TESTES_CONSOLIDACAO.txt. As seções abaixo são históricas. Nenhum EXE/APK foi gerado nesta revisão.

# AutoForm AI 1.22.0 Alpha — Lote 22

**Somente dados fictícios. NO-GO Beta.** Consulte MANUAL_COMPLETO.md, AUDITORIA_LOTE22.md, MATRIZ_FUNCIONAL.md, CHECKLIST_DISTRIBUICAO.md e TESTES.txt.

# AutoForm AI 1.21.0 Alpha — Lote 21

**Início rápido atualizado:** Windows, Python 3.11+ com Tcl/Tk e launcher `py`. Extraia o ZIP e execute `INICIAR.cmd`. O programa verifica a mudança no hash de requirements.txt para reinstalar dependências quando necessário. Use somente dados fictícios. Consulte `WINDOWS_LOTE18.md` para instalação, diagnóstico, backups e compilação. Os instaladores EXE e APK não foram gerados. A navegação externa automatizada permanece bloqueada. 171 testes Python aprovados em Linux e smoke test Tk com 17 abas. As instruções antigas abaixo são históricas; em caso de divergência prevalecem o manual do lote atual e as restrições de segurança dos lotes 11–18.

---

# AutoForm AI v0.8.0 — Lote 08
Protótipo cumulativo desktop, local e experimental. Use dados fictícios até revisão de segurança. Preserva o núcleo e os testes do Lote 01.

## Windows
Instale Python 3.11+ com Tcl/Tk e o launcher py. Extraia o ZIP. Execute `INICIAR.cmd` ou abra PowerShell nesta pasta:
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m autoform.gui
```
Crie um cofre novo (.afa), escolha uma senha de pelo menos 12 caracteres, selecione um campo e clique Editar. Confirme apenas informações verdadeiras. Clique Salvar para persistir. Bloquear fecha o perfil na interface. Guarde uma cópia do arquivo criptografado e a senha separadamente; não há recuperação de senha.

## Testes
`python -m unittest discover -s tests -v`
16 testes aprovados em Linux; inicialização e montagem das abas verificadas em display virtual. Não testado em Windows ou Android.

## Arquitetura e limites
Python/Tkinter é uma interface provisória para validar o núcleo sem Flutter SDK. A interface definitiva compartilhada Windows/Android continua planejada. O cofre usa JSON autenticado com AES-GCM e Scrypt, não SQLCipher/SQLite ainda. Histórico inclui valores anteriores; remover um campo não elimina seu histórico. Não abra o mesmo cofre em duas instâncias simultâneas. Não há bloqueio automático, limpeza garantida da memória, auditoria externa, OCR, IA generativa, anexação ou integração com sites. O simulador utiliza regras do lote anterior e não interage com páginas reais. Sem sincronização. Não é um instalador EXE/APK.

## Próximo lote
Importação de PDF, DOCX e imagens, OCR e revisão de fatos extraídos, sem substituir fatos confirmados automaticamente.

## Lote 03 — Documentos e OCR

Execute `INICIAR.cmd` no Windows (Python 3.11+). Para OCR instale Tesseract 5 com dados de idioma `por` e `eng`, incluindo o executável no PATH ou definindo AUTOFORM_TESSERACT com seu caminho. PDF com texto, DOCX e TXT não exigem o executável OCR. Instalação do Tesseract: https://tesseract-ocr.github.io/tessdoc/Installation.html

Abra/crie um cofre, entre em Documentos, importe um arquivo e confira o texto. Selecione uma proposta e clique em Revisar e aprovar campo. Divergências exigem confirmação explícita. Salve o cofre. A exportação cria uma cópia não criptografada e não sobrescreve arquivos existentes.

Limites experimentais: 10 MB por arquivo, 30 MB de originais por cofre, 20 páginas por PDF, 20 milhões de pixels por imagem e 200 mil caracteres extraídos. O OCR é síncrono e pode bloquear temporariamente a interface; o Tesseract pode criar temporários locais. Não há isolamento de parsers, auditoria de segurança, detecção robusta de qualidade ou extração estruturada de experiências. Use apenas documentos fictícios/confiáveis. A classificação é heurística. PDF com pouco texto usa OCR por página; páginas mistas podem perder texto de imagens. PyMuPDF tem licença AGPL/comercial, a revisar antes de distribuição comercial. Nenhuma integração com sites ou Android nesta versão.

Testes: `python -m unittest discover -s tests -v`. O teste OCR requer Tesseract, idiomas e fonte DejaVuSans; a suíte foi executada em Linux.

## Lote 04 — Inteligência e auditoria (0.4.0)
Abra o cofre pela interface (INICIAR.cmd no Windows) e selecione a aba Inteligência. Informe pergunta, contexto, tipo, limite e opções separadas por |. Para treinar uma associação, informe a URL do site, escolha a chave na lista à direita e clique em Memorizar associação; confirme e salve o cofre. A associação usa origem HTTP(S), pergunta, contexto, tipo, formato, limite e opções. Auditar perfil lista inconsistências e registros não confirmados. O simulador anterior permanece disponível.

O motor é determinístico, baseado em equivalências e contexto, não um modelo generativo ou embeddings. Não navega nem interage com sites, não anexa arquivos, não resume textos e não resolve calendários gráficos. A memória usa associações manuais, não aprendizado estatístico. A auditoria é parcial. A extração documental permanece a do lote 03. Use dados fictícios até auditoria de segurança. Testes unitários executados em Linux; GUI nova não testada visualmente, Windows e Android não testados.

Testes: `python -m unittest discover -s tests -v`.

## Lote 05 — v0.5.0
Na aba Carreira IA, informe cargo, empresa e descrição da vaga; escolha currículo, carta, mensagem ou resumo e clique Gerar. Use apenas dados fictícios confirmados no perfil. Para currículo mestre, deixe a vaga e cargo vazios. Analisar vaga calcula somente sobreposição lexical, não compatibilidade real. O limite de caracteres seleciona linhas completas e alerta sobre omissões; não faz paráfrases. Revise o resultado e salve a versão no cofre (clique Salvar na janela principal para persistir). Histórico permite visualizar versões anteriores. Exportar gera PDF, DOCX ou TXT sem criptografia: proteja esses arquivos. Não há IA generativa, validação independente de afirmações, comparação visual de versões ou garantia ATS. A interface não foi testada visualmente no Windows ou Android. Não use dados reais até auditoria de segurança.

## Lote 06 — Assistente Web experimental

Instale as dependências pelo INICIAR.cmd e, no PowerShell, execute:

```powershell
.\.venv\Scripts\python.exe -m playwright install chromium
```

Para testar, em outro PowerShell na pasta do projeto:

```powershell
.\.venv\Scripts\python.exe -m http.server 8000 --bind 127.0.0.1 --directory examples
```

Abra o programa e um cofre fictício. Na aba Web, abra http://127.0.0.1:8000/form.html. Cadastre previamente nome, nascimento, cidade, e-mail e competências confirmados. Selecione cada campo e autorize a operação. Reanalise após mudanças. Escolha anexos explicitamente. Encerre e registre o relatório; clique Salvar no cofre. O navegador isolado é fechado ao encerrar a sessão.

A versão não submete formulários automaticamente, não automatiza login, não contorna CAPTCHA e restringe LinkedIn/Indeed. O filtro experimental de rede não é um sandbox de segurança: páginas podem transmitir valores por GET, redirecionamentos, WebSockets ou outros mecanismos. Use somente formulários de teste confiáveis e dados fictícios. Não há garantia de impedir transmissão ou efeitos remotos. O filtro também pode impedir o funcionamento normal de sites. Não há suporte a calendários personalizados, iframes, componentes ARIA personalizados, múltiplas páginas automatizadas ou seleção automática de anexos do cofre. Anexação significa seleção no input local, não confirmação de recebimento pelo servidor. Relatórios registram operações, não sucesso de candidatura. A recuperação de texto é tentativa local, não transacional. Interface síncrona pode bloquear durante operações. A interface não foi testada visualmente neste lote. A navegação HTTP foi bloqueada por política administrativa no ambiente de testes; os 12 testes web foram executados com HTML em memória e Chromium real. A verificação POST em página isolada não comprova a eficácia do filtro em sites externos.

Testes: `python -m unittest discover -s tests -v` (requer Chromium instalado e dependências). A suíte usa Chromium do sistema quando disponível, ou o instalado pelo Playwright.

## Lote 07 — Memória de sites
Na aba Web, analise um formulário de teste e clique **Salvar mapa**. Informe um identificador estável (ex.: cadastro), sem dados pessoais. Salve o cofre. Após alterar a página, repita com o mesmo identificador. Na aba Sites, consulte o relatório usando a mesma origem e identificador. A impressão digital ignora valores e ordem dos campos; alterações de ID/nome com estrutura semântica única são candidatas a reparo, não associações aplicadas automaticamente. Mudanças de restrições exigem revisão. Versões anteriores ficam no cofre. Metadados da página podem conter dados pessoais: use somente páginas fictícias e confiáveis. O catálogo de 18 plataformas é classificação por domínio, não homologação ou autorização de automação. LinkedIn e Indeed permanecem em assistência externa. Para listas ARIA personalizadas, clique Lista ARIA e informe o texto exato da opção; revise o resultado. Calendários personalizados, iframes, retomada de sessão e adaptadores específicos reais ainda não implementados. Testes de navegador utilizam HTML controlado, sem navegação externa. Não há submissão automática. O relatório TESTES.txt contém a execução cumulativa atual.

## Lote 08 — Central de empregos

Abra um cofre e selecione a aba **Empregos**. Cadastre vagas manualmente ou importe CSV UTF-8 de uma fonte que autorize a importação. Exemplo fictício em `examples/vagas.csv`. Colunas obrigatórias: role, company, url (HTTPS), description, source. Opcionais: location, mode, salary (mensal em BRL, número sem separador de milhar). A confirmação de autorização é responsabilidade do usuário. Não há coleta automática externa nem envio de candidaturas.

Use os filtros para buscar na base local. A cobertura lexical não é uma estimativa de chance de contratação nem comprova nível de habilidade. Duplicatas por URL normalizada são ignoradas; coincidências de cargo, empresa e local são apenas sinalizadas. Alertas de fraude são heurísticos e não constituem verificação da empresa.

Selecione uma vaga e clique em Prévia para gerar currículo e carta usando fatos confirmados; revise e clique em Arquivar documentos. Os documentos são vinculados ao histórico Carreira IA. Registre manualmente a situação e entrevistas (data ISO 8601 com fuso). Salve o cofre após mudanças. Exportar cria relatório JSON **sem criptografia**. Use somente dados fictícios até auditoria de segurança. Interface ainda não testada visualmente em Windows/Android.

## Lote 09 — aplicativo complementar Flutter (experimental)
O desktop Python dos lotes 01–08 permanece disponível via INICIAR.cmd. O novo diretório mobile contém código-fonte Flutter compartilhado para Android e Windows, não um aplicativo compilado. Consulte mobile/CONFIGURACAO.md para gerar os runners e instalar dependências.

### Transferência offline PC → celular → PC
Feche a interface desktop antes de importar ou exportar. Use somente dados fictícios. No PowerShell, na pasta do projeto, execute (substitua os caminhos):

```powershell
.\.venv\Scripts\python.exe -m autoform.transfer export perfil.afa envio.afs
```
Informe as senhas interativamente. Transfira o arquivo AFS por um meio confiável, abra-o no aplicativo Flutter com a senha de transferência, consulte os fatos confirmados e adicione rascunhos digitados ou provenientes do OCR. Exporte um novo AFS antes de bloquear; o original não é modificado. Retorne o arquivo ao PC:

```powershell
.\.venv\Scripts\python.exe -m autoform.transfer import perfil.afa retorno.afs
.\.venv\Scripts\python.exe -m autoform.transfer drafts perfil.afa
```
A importação exige confirmação SIM, cria cópia criptografada do cofre anterior e rejeita alterações concorrentes ou modificações dos fatos originais. Revise e cadastre os rascunhos manualmente na interface. Não existe mesclagem automática nem bloqueio de concorrência entre processos; mantenha o desktop fechado. Não compartilhe a senha pelo mesmo canal do arquivo. O pacote inclui todo o cofre, inclusive documentos: trate-o como informação sensível. Não há recuperação de senha. Não existe sincronização de rede, integração Google ou serviço Android Autofill neste lote.

Formato AFS1: 4 bytes ASCII AFS1, sal aleatório de 16 bytes, nonce de 12 bytes, ciphertext AES-256-GCM seguido da tag de 16 bytes; AAD AFS1; chave PBKDF2-HMAC-SHA256 600000 iterações, UTF-8, 32 bytes. JSON interno versionado com base SHA-256 do estado Python e profile. O hash é opaco ao cliente. O cofre AFA1 original permanece inalterado. O formato e o fluxo Python foram testados; interoperabilidade Dart ainda não comprovada.

### Verificação cumulativa
Foram preservados os módulos finais do Lote 08, incluindo pendências e integração web. 94 testes Python passaram em Linux; compileall aprovado. Flutter/Dart, APK e EXE não verificados por ausência dos SDKs e ambientes nativos.

## Lote 10 — 1.0 Alpha
Consulte AUDITORIA.md para inventário, riscos e roadmap. A navegação web externa foi desativada preventivamente; use apenas formulários locais confiáveis e dados fictícios. Diagnóstico: DIAGNOSTICO.cmd ou python -m autoform.doctor. Backup autenticado, sem sobrescrita: `python -m autoform.backup perfil.afa copia.afa` (feche outros processos). Para restaurar, abra a cópia como cofre separado. Limite de 64 MiB por cofre. O inicializador instala dependências na primeira execução bem-sucedida; para atualizar dependências, remova .venv/autoform-setup-10.ok. Scripts de build em distribution/; não são instaladores compilados. 101 testes Python aprovados; Flutter/Windows/Android não testados. Não houve auditoria externa completa.

## Lote 11 — 1.1.0-alpha

O navegador abre exclusivamente o exemplo HTML integrado, sem navegar ao endereço indicado. O endereço local serve apenas para identificar o mapa e as permissões. A sessão opera offline, bloqueia requisições HTTP via roteamento, WebSockets e service workers. Não é uma sandbox de sistema operacional: use somente dados fictícios e páginas controladas. A aba Web permite bloquear um campo ou voltar a exigir aprovação; todo preenchimento continua exigindo aprovação individual. Bloqueios são vinculados à origem e à assinatura estrutural do campo; alterações de estrutura requerem nova revisão.

O cofre usa bloqueio cooperativo de arquivo e comparação SHA-256 da revisão criptografada. Se duas sessões abrirem a mesma versão, a segunda gravação será rejeitada após a primeira salvar. Reabra o cofre após preservar manualmente as alterações pendentes. Não remova o arquivo lateral `.lock`; ele não contém dados pessoais. O mecanismo não protege contra programas externos que ignorem o bloqueio, aliases de arquivos, sistemas de arquivos remotos ou adulteração do sistema operacional.

### Backups versionados e recuperação

```powershell
.\.venv\Scripts\python.exe -m autoform.backup perfil.afa backups --mode version
.\.venv\Scripts\python.exe -m autoform.backup backups recuperado.afa --mode recover
```

A recuperação verifica autenticação criptográfica e estrutura do perfil, ignora cópias inválidas e escolhe a primeira válida em ordem lexicográfica decrescente (nomes gerados contêm data UTC). Não sobrescreve o cofre original. Backups são manuais; não há retenção automática nem garantia de recuperação de toda falha física. Preserve a senha e mantenha cópias em dispositivos separados. Não use dados reais até auditoria independente e homologação.

## Lote 12 — IA avançada (1.2.0 Alpha)
Abra a aba **IA avançada**. Offline é o padrão. Escolha redação ou campo, informe a vaga/pergunta e gere uma proposta. Revise antes de salvar ou exportar. No modo Ollama, instale e execute Ollama separadamente, obtenha um modelo compatível com chat JSON e informe seu nome. O endereço é fixo em 127.0.0.1:11434. No modo OpenAI, informe um modelo compatível com Chat Completions e JSON e a chave quando solicitada; há possíveis custos. Consentimento é solicitado a cada operação. Não use dados reais nesta fase. Trechos profissionais podem conter dados pessoais inseridos pelo usuário, e o contexto também pode conter tais dados. Não há anonimização automática. A chave não é persistida pelo módulo. A API de embeddings é opcional e acessível pelo código, não pela interface. Cache em memória por instância (na interface, por operação). O modelo apenas seleciona IDs de trechos existentes; não produz redação livre. Currículos continuam determinísticos. RAG inicial recupera trechos do perfil, não documentos brutos. Falhas de seleção retornam ao motor local. A aba ainda não foi testada visualmente. A rede web permanece bloqueada; os conectores IA são independentes. Não há garantia de que Ollama não utilize recursos remotos: configure modelo local e rede conforme necessário.

## Lote 13 — 1.3.0 Alpha

Consulte [INTEGRACAO_LOTE13.md](INTEGRACAO_LOTE13.md) para conectores de vagas, extensão experimental, exemplos de etapas e calendário, testes e limitações.

## Lote 14 (1.4.0 Alpha)
Veja MOBILE_LOTE14.md para transferência seletiva, pareamento por ticket criptografado e mesclagem de rascunhos. Consulte mobile/CONFIGURACAO.md para integração Android nativa manual. Não há APK compilado, Autofill funcional ou sincronização online. Use dados fictícios.

## Lote 15 — Produtividade (1.5 Alpha)
Na aba Produtividade, abra um cofre fictício e escolha um comando no seletor editável. Use o botão Lembretes para consultar prazos, Nova tarefa para cadastrar uma pendência associada à vaga e Proposta para calcular valores comparáveis mensais e por hora. Configure a antecedência em horas. Ctrl+Tab e Tab permitem navegação básica. Os documentos continuam usando os modelos determinísticos de Carreira IA.
Consultas Google exigem token OAuth temporário obtido separadamente e consentimento a cada operação. Não cole senhas nem tokens de atualização. Não há integração com as conexões do ChatGPT. Veja PRODUTIVIDADE_LOTE15.md.

## Lote 16
Consulte MANUAL_COMPLETO.md, AUDITORIA_LOTE16.md, COMPATIBILIDADE.csv e CHECKLIST.md. Versão 1.6.0 Alpha; não homologada para dados reais.

## Lote 17 — 1.7.0 Alpha
Veja SEGURANCA_LOTE17.md para correções, critérios de aceitação e limitações. Exportações não sobrescrevem arquivos existentes. Migração verificada: `python -m autoform.migration origem.afa destino.afa`.

## Lote 19
Veja INTEGRACAO_LOTE19.md para instalar experimentalmente a ponte Native Messaging e testar anexação local diretamente do cofre. A extensão não preenche campos e a navegação externa permanece bloqueada. 179 testes Python aprovados em Linux; Windows/Edge/Chrome Native Messaging e APIs reais não homologados.

## Lote 20
Veja IA_LOTE20.md: pesquisa documental local, redação restrita por evidências, privacidade, OCR e modelos de exportação. 191 testes Python aprovados em Linux. Provedores reais e compilação nativa pendentes.

## Lote 21
Veja MOBILE_LOTE21.md para melhorias móveis, transferência seletiva e limitações. 194 testes Python aprovados; APK não compilado.

## Lote 23
Consulte [BUILD_LOTE23.md](BUILD_LOTE23.md) para os pipelines e procedimentos de compilação. Nenhum binário foi produzido.

## Lote 24
Revisão de segurança: lock, criação sem sobrescrita, recuperação Android e CI manual. Consulte SEGURANCA_LOTE24.md.

## Lote 25
Diagnóstico de integrações opt-in: consulte INTEGRACAO_LOTE25.md. Versão 1.25.0-alpha, sem homologação externa.

## Lote 26 — consolidação final Alpha
Consulte MANUAL_COMPLETO.md, AUDITORIA_LOTE26.md, MATRIZ_FUNCIONAL.md, CHECKLIST_DISTRIBUICAO.md e PLANO_OPERACIONAL.md. 220 testes aprovados em Linux. Nenhum instalador compilado. Somente dados fictícios.

## Revisão corretiva final
Leia REVISAO_FINAL.md antes de qualquer distribuição. As instruções atuais de compilação estão em distribution/README.md e mobile/CONFIGURACAO.md.

Revisão pré-compilação adicional: consulte [VERIFICACAO_PRE_BUILD.md](VERIFICACAO_PRE_BUILD.md) para resultados e bloqueadores.

## Evolução integrada 1.26 (sem novo lote)

Consulte `EVOLUCAO_1.26.md` para os incrementos, os 243 testes aprovados e os limites atuais. Use a demonstração fictícia e a central de qualidade na tela Início. O novo OCR multipágina e a revisão de requisitos são locais. O produto permanece Alpha e não possui EXE/APK homologados.

## Finalização incremental
Veja FINALIZACAO_1.26.md para correção manual de perspectiva, autorização estrita e resultados de 282 testes.
