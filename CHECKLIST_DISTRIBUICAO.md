# Atualização vigente: NO-GO Beta

276 testes Python locais aprovados. Smoke ampliado executado em código-fonte, não em binário. Revogação seletiva local e formulários complexos controlados testados. Gates nativos, CVE, auditoria, integrações reais, isolamento independente e assinatura continuam pendentes. Veja ATUALIZACAO_1.26.md.

# Gates de distribuição — NO-GO Beta

| Prioridade | Gate | Evidência exigida | Situação |
|---|---|---|---|
| P0 | Windows | EXE e instalador assinados; instalação limpa e desinstalação preservando cofre; OCR/Chromium provisionados | Pendente |
| P0 | Android | flutter analyze/test, APK release assinado, instalação em aparelhos reais e teste de ciclo de vida | Pendente |
| P0 | Segurança | Auditoria independente, CVEs altas/críticas mitigadas, dependências transitivas com hashes, ACL NTFS, testes de vazamento | Pendente |
| P0 | Recuperação | Kill do processo em etapas de gravação, concorrência multiprocesso, restauração autenticada e rollback de migração | Parcial Linux; ciclos repetidos e interrupção pré-publicação testados |
| P0 | Privacidade | Consentimento, exportação/exclusão, temporários, retenção, revogação e avaliação LGPD | Parcial |
| P0 | Automação | Teste instrumentado de rede, permissão por origem/campo, nenhum envio sem ação humana, autorização da plataforma | Pendente; bloqueada |
| P1 | Google | OAuth real por escopo, expiração/revogação, paginação, importação segura de arquivos e eventos | Simulação |
| P1 | IA | Modelos reais, conjunto de avaliações, nenhuma afirmação sem evidência, orçamento e cancelamento | Simulação/parcial |
| P1 | Vagas | Três APIs reais, tratamento 429/paginação, deduplicação; assistência manual em sites restritos | Simulação |
| P1 | Mobile | PC–Android–PC, Keystore, biometria, OCR, Autofill consentido e compartilhamento seguro | Código não compilado |
| P1 | Estabilidade | Medições p50/p95 de abertura, OCR, IA, memória e sessão longa em dispositivos alvo; limites definidos antes da homologação | Benchmark sintético local executado; dispositivos pendentes |
| P1 | Acessibilidade | Navegação sem mouse, foco visível, escala 200%, NVDA e TalkBack | Pendente |
| P2 | Produtividade | Notificações do sistema, atualização de tarefas, integração de agenda | Parcial |


## Decisão 26
NO-GO Beta. Nenhum binário produzido, nenhuma integração externa homologada. Acompanhe os gates existentes em PLANO_OPERACIONAL.md, sem novos lotes.
