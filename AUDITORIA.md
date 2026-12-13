# AutoForm AI 1.0 Alpha — revisão interna do Lote 10

Escopo: revisão direcionada de armazenamento, transferência, perfil, motor web, inicialização, distribuição e regressão. Não é auditoria externa completa, teste de invasão, certificação LGPD ou homologação comercial. 101 testes Python aprovados em Linux (94 anteriores + 7 novos); Flutter, Windows, Android e instaladores não executados. Consultar TESTES.txt e DIAGNOSTICO.json.

## Inventário de requisitos desde o início
| Área | Estado e lacunas |
|---|---|
| Perfil universal | Cadastro, origem, confirmação, histórico; catálogo parcial, sem SQLCipher |
| Documentos | PDF/DOCX/imagens/TXT, OCR local, duplicatas; limites e extração por regras; qualidade variável |
| Inteligência semântica | Regras, sinônimos, contexto, memória supervisionada; embeddings e IA generativa pendentes |
| Redação | Currículos, cartas, mensagens, limites, exportação PDF/DOCX/TXT; modelos determinísticos, sem auditor independente ou homologação ATS |
| Web | Texto, datas HTML, select, opções, anexos, campos dinâmicos, validação; testes locais; navegação externa desativada neste lote |
| Sites | Catálogo 18, mapas e sugestões de reparo; nenhum adaptador homologado ao vivo; calendários personalizados e iframes pendentes |
| Empregos | Importação CSV autorizada, filtros, ranking lexical, candidaturas, entrevistas, pendências e relatórios; sem busca externa/API ou integração de e-mail |
| Mobile | Fonte Flutter, OCR e biometria experimental, transferência manual AFS; sem teste Dart, Keystore, Autofill, APK ou sincronização automática |
| Segurança | AES-GCM/Scrypt AFA1, PBKDF2 AFS1, backup autenticado e limites; sem auditoria independente, bloqueio concorrente ou garantia de exclusão segura |
| Distribuição | Scripts Windows PyInstaller/Inno Setup e Android debug; sem compilação nativa, assinatura ou instaladores prontos |

## Riscos e medidas
- Alto: scripts de páginas podem transmitir dados por GET ou canais alternativos. Navegação externa desativada; localhost também deve ser confiável. Não é sandbox de segurança.
- Alto: processos concorrentes podem sobrescrever cofre; manter GUI fechada durante operações de CLI. Backup não é mecanismo de lock.
- Alto: dados exportados em PDF/DOCX/JSON/TXT são claros; arquivos AFS incluem o cofre integral. Minimização de dados e permissões específicas ainda necessárias.
- Alto: Flutter mantém dados em memória e não usa Keystore; cache de imagens pode persistir. Não usar documentos reais.
- Médio: dependências por intervalos não são builds reproduzíveis; análise de vulnerabilidades/licenças (incluindo PyMuPDF) e lockfiles pendentes.
- Médio: limites 64 MiB para cofre/pacote; grandes coleções podem precisar de migração. Sem recuperação de senha.
- Médio: validação estrutural do perfil não cobre todos os módulos auxiliares, nem garante veracidade factual.
- Médio: OCR e automação síncronos podem travar interface temporariamente. Inicializador evita reinstalar dependências após primeiro sucesso; benchmark não realizado.

## Próximos lotes propostos
11 — isolamento web, autorização por origem/campo/anexo, testes de exfiltração, concorrência e recuperação do cofre.
12 — IA local/online opcional, embeddings, geração com evidências e auditoria independente de afirmações.
13 — conectores autorizados de vagas, homologação por plataforma, calendários/listas/iframes e testes de regressão específicos; assistência externa em plataformas restritas.
14 — Android nativo, Keystore, Autofill, testes cruzados AFS, persistência offline, sincronização seletiva e conflitos.
15 — integração Gmail/Drive/Agenda com OAuth e escopo mínimo, notificações, UX e acessibilidade.
16 — testes nativos, auditoria externa, licenças, builds reproduzíveis, assinatura, distribuição beta e atualização segura.

Critério de liberação: testes nativos aprovados, revisão de segurança independente, permissões web comprovadas e documentação de privacidade. Até então, usar dados fictícios.
