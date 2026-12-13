# Lote 13 — integração experimental

## Utilização
Na aba Empregos, clique em Consultar API pública, informe Greenhouse, Lever ou Ashby, o identificador público do quadro de vagas e o nome correto da empresa. Confirme a autorização. A consulta é síncrona, pode bloquear a interface temporariamente e não envia o perfil. Não há paginação automática, atualização de vagas existentes ou descoberta global de empresas. Use apenas fontes cujo uso seja permitido. Endpoints documentados em https://developers.greenhouse.io/job-board.html, https://github.com/lever/postings-api e https://developers.ashbyhq.com/docs/public-job-posting-api.

Na aba Web, mantenha a origem localhost e escolha o exemplo de duas etapas. Use o botão Etapa / calendário de teste e informe exatamente Próxima etapa ou Data 1990-05-15. São botões explicitamente marcados no exemplo, não um resolvedor universal de calendários. A data do exemplo é fictícia; revise antes de prosseguir. Associação offline permite escolher uma chave manualmente; a função suggest aceita um Engine configurado por código, mas a interface não conecta automaticamente ao provedor remoto. Não há submissão automática.

A extensão Manifest V3 pode ser carregada como extensão não empacotada em chrome://extensions ou edge://extensions. Ative modo de desenvolvedor e selecione a pasta extension. Abra somente o exemplo local confiável. A extensão apenas lê tipos e obrigatoriedade, sem valores, sem armazenamento e sem comunicação com o cofre. Não foi carregada em um navegador neste ambiente; apenas sintaxe JS e manifesto foram verificados.

## Compatibilidade e limitações
- APIs: normalizadores testados com respostas fictícias; conexão real não homologada.
- Greenhouse, Lever e Ashby: conectores de leitura, não adaptadores de candidatura.
- LinkedIn e Indeed: assistência externa; outras plataformas: catálogo, sem homologação de automação.
- Chromium: testes reais em HTML controlado, offline. Navegação externa continua bloqueada.
- Listas ARIA: motor anterior; calendário e etapas exigem botões marcados no fixture.
- Anexos: filtragem de candidatos do cofre por tamanho e formato via função Python; transferência direta do cofre e ranking semântico ainda pendentes. Anexação de arquivo externo preservada.
- IA: sugestões por Engine, sem conexão real testada; associação explícita antes de aplicar. Não constitui interpretação generativa universal.
- Não há validação Windows, Android, Chrome/Edge extension ou auditoria independente. Use dados fictícios.
- 134 testes Python aprovados; 11 novos. Primeira execução falhou por mensagem de bloqueio externa diferente; contrato restaurado e suíte repetida com sucesso.
