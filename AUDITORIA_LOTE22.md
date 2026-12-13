# Auditoria interna de lançamento — 1.22.0-alpha

Base: ZIP Lote 21 (110 arquivos, CRC íntegro). Revisão direcionada dos contratos, documentação e componentes críticos; não é revisão exaustiva independente. A especificação foi reconstruída dos requisitos e checklists cumulativos disponíveis, não de uma transcrição integral de todas as conversas originais.

## Alterações
- OAuth desktop experimental: navegador do sistema, callback IPv4 loopback em porta efêmera, state aleatório, PKCE S256, escopo único, troca HTTPS sem redirecionamento, resposta limitada, sem persistência de tokens ou refresh. Cliente desktop Google Cloud fornecido pelo usuário. Testes unitários com transporte simulado; sem credenciais reais. Não garante revogação remota, cancelamento imediato nem limpeza de memória. Uma consulta iniciada pode continuar depois de bloquear o cofre.
- Google leitura: JSON estrito (duplicatas e números não finitos rejeitados). Não importa arquivos, não envia mensagens, não cria eventos. Paginação automática não implementada.
- Painel: contador periódico de compromissos/tarefas enquanto desbloqueado, sem exibir detalhes; não é notificação do sistema ou serviço em segundo plano. Intervalo 60 s. Não há benchmark que comprove melhoria de desempenho.
- Versão harmonizada nos metadados Python, extensão, Flutter e Inno Setup.
- Acessibilidade: preservados atalhos e navegação; não homologada com leitores de tela. Nenhuma alegação de conformidade WCAG.

## Riscos e gates
P0: compilação nativa inexistente; ausência de auditoria CVE e independente; ACL NTFS e recuperação por interrupção não homologadas; documentos/exportações em texto claro e temporários após crash; isolamento Chromium não equivale a sandbox de SO; Android Keystore/biometria e interoperabilidade sem teste. Não use dados reais.
P1: APIs Google, Ollama/OpenAI, Greenhouse/Lever/Ashby sem execução real; integração extensão-host apenas protocolo testado; automação externa bloqueada; IA restrita a evidências, não redação livre; OCR limitado; acessibilidade e estabilidade de longa duração sem avaliação.

## Ambiente
Linux, Python, Chromium, Tesseract e Xvfb disponíveis. Windows, PyInstaller, Inno Setup, Flutter, Dart, Android SDK, Gradle e adb indisponíveis. Scripts nativos preservados, sem binários ou assinatura. Não houve tentativa de instalação de SDKs externos ou acesso a contas. Consulte TESTES.txt e GUI_TESTE.txt para resultados efetivos.

## Decisão
NO-GO Beta. Alpha 1.22.0. Encerrar lotes de construção não equivale a encerrar requisitos. Critérios em CHECKLIST_DISTRIBUICAO.md. Não promover a Beta por número de testes ou módulos.
