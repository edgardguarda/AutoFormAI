# Lote 15 — Relatório técnico

## Entrega
- `productivity.py`: comandos exatos normalizados, relatórios, prazos, roteiro de entrevista baseado em registros confirmados, cálculo de propostas com Decimal e configuração no cofre.
- `google_read.py`: GET para endpoints fixos Gmail, Drive e Calendar, consentimento por operação, token temporário, sem redirecionamentos, limite de 1 MB, timeout de conexão. Gmail lista IDs e permite consulta individual de cabeçalhos pela função; Drive lista metadados e Calendar lista eventos do calendário principal. A interface exibe a primeira página JSON, não importa automaticamente ao cofre.
- `productivity_gui.py`: aba desktop, execução de consultas em thread, snapshots para comandos locais, resultados só na interface da sessão correspondente. Os dados Google não são enviados à IA nem gravados automaticamente. Uma operação de rede já iniciada não pode ser cancelada imediatamente. Não há notificações do sistema nem execução com o aplicativo fechado.
- Modelos de currículo, carta e resumo reutilizados do motor anterior; não há novos layouts. Acessibilidade limitada a controles Tk e navegação básica por teclado, sem teste de leitor de tela.

## Google
Configure um cliente OAuth no seu próprio projeto Google Cloud e obtenha um token de acesso temporário pelos mecanismos oficiais, com o escopo necessário. A aplicação não implementa o fluxo OAuth, renovação ou revogação de tokens. O código não verifica o escopo efetivamente concedido pelo servidor, mas limita suas próprias operações a GET. Não use tokens com permissões amplas. Não há envio de e-mail, criação de eventos, download de documentos nem leitura integral de mensagens. Consultas reais não foram realizadas; use dados fictícios. Não copie tokens em logs ou relatórios.
Referências: https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list ; https://developers.google.com/workspace/drive/api/guides/api-specific-auth ; https://developers.google.com/identity/protocols/oauth2/scopes

## Limitações
Comandos por vocabulário fixo, não agente generativo. Relatórios em tela e exportação anterior do módulo de empregos. Configurações restritas à antecedência. Outros módulos ainda podem bloquear a interface. Não há verificação de acessibilidade completa, homologação externa, compilação Android/Windows, nem auditoria independente. Navegação externa automatizada permanece bloqueada. Use somente informações fictícias até homologação.
