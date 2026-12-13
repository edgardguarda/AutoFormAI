# Auditoria interna direcionada — Lote 16
Escopo: revisão dos requisitos da conversa e inspeção focalizada de perfil, cofre, transferências, IA, produtividade, navegador, diagnóstico e scripts de distribuição. Não é auditoria independente, pentest, revisão exaustiva de todas as linhas ou certificação LGPD.

| Achado | Tratamento | Risco restante |
|---|---|---|
| Exportação exclusiva usava permissões padrão do processo | criação com modo 0600 em POSIX | ACL Windows não verificada; escrita interrompida pode deixar arquivo parcial |
| Decodificação direta do cofre sem limite superior | limite aplicado antes da derivação | limites de memória e autenticação não equivalem a sandbox |
| Histórico malformado e registros confirmados com datas invertidas aceitos na importação | validação de estrutura e datas | esquema de extensões do perfil ainda incompleto |
| JSON AFS aceitava NaN | serialização estrita | interoperabilidade Dart pendente |
| Propostas com expoentes extremos ou horas quase zero | limites numéricos | não é cálculo trabalhista |
| Embeddings malformados e números enormes | validação dos elementos e magnitude | desempenho de modelos reais não medido |
| Executor da aba produtividade não encerrado ao destruir a aba | cancelamento pendente e shutdown | operação de rede já em andamento pode terminar posteriormente |
| Atalhos ausentes | Ctrl+S e Ctrl+L | leitores de tela não homologados |
| Versão desatualizada em interface e instalador | 1.6.0-alpha | build nativo não executado |

## Bloqueadores Beta
- P0: isolamento web real, autorização por origem e prevenção de exfiltração; navegação externa permanece bloqueada. Não há automação real homologada.
- P0: auditoria independente, proteção de temporários, revisão de ACL Windows, modelo de ameaça e dependências (sem scanner de vulnerabilidades atualizado nesta execução).
- P0: build Android/Windows, testes de instalação, biometria/Keystore e interoperabilidade Dart/Python. Não há binários nem assinatura.
- P1: OAuth completo, conectores reais, IA real e auditor de paráfrases, testes ATS e acessibilidade.
- P1: esquema completo e migração de cofre, testes de recuperação após interrupção, mesclagem e sincronização de rede.
- P1: medir latência OCR/IA, uso de memória, operações concorrentes e responsividade; não se reivindica ganho de desempenho medido.

Decisão: manter Alpha. Não usar dados pessoais reais. Os testes verificam cenários específicos, não ausência de vulnerabilidades. O teste de conflito móvel foi corrigido para usar um evento válido de histórico, mantendo a verificação de conflito; o caso inválido agora tem teste próprio.
