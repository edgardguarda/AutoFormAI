# Lote 17 — revisão direcionada de segurança (1.7.0-alpha)

## Correções verificadas
- `safeio.publish`: gravação em arquivo temporário no mesmo diretório, fsync e publicação atômica. Para arquivos novos, hard link sem sobrescrita; se não suportado, falha sem recorrer a gravação insegura. Em POSIX, fsync do diretório. Falha após a publicação pode deixar o resultado já gravado; reabra e confira antes de repetir.
- Cofre, backup, transferência, documentos, relatórios e exportações profissionais passam pelas rotinas de escrita revisadas. Exportações em claro não são criptografadas; arquivos temporários de exportação podem sobreviver a encerramento forçado. Em POSIX, modo 0600. ACL Windows não validada.
- OCR por stdin/stdout do Tesseract, sem criar arquivo de imagem em claro pelo aplicativo. O executável e o ambiente continuam sendo confiáveis por pressuposto; não há sandbox de parser.
- Leitura limitada de arquivos regulares, recusa de symlink final e FIFO em POSIX. Não protege de todas as corridas em diretórios controlados por terceiros nem de junctions Windows.
- JSON estrito rejeita chaves duplicadas, NaN, Infinity e overflow de floats. Schema booleano rejeitado. A validação de todas as extensões opcionais do perfil permanece incompleta.
- Backup usa o mesmo decodificador estrito do cofre. Bloqueio cooperativo e comparação de revisão anteriores preservados.
- `python -m autoform.migration origem.afa destino.afa` cria e verifica uma cópia recriptografada schema 1, sem alterar original. Não é migração para SQLCipher nem suporta schemas desconhecidos.

## Dependências
Inventário das sete dependências diretas instaladas em DEPENDENCIAS_TESTADAS.txt; não é lockfile transitivo. `pip check` registrou incompatibilidade de MoviePy (não utilizado pelo AutoForm) com Pillow no ambiente compartilhado. pip-audit não instalado; nenhuma consulta CVE executada. Não há evidência de ausência de vulnerabilidades. Use ambiente virtual dedicado. PyMuPDF exige revisão de licença antes da distribuição comercial.

## Isolamento e plataformas
Revisão do WebSession: offline, interceptação de requisições e WebSocket, service workers bloqueados; navegação externa continua proibida. Não há sandbox de SO independente nem proteção comprovada contra canais laterais. Não foi modificada a camada nativa Android: manifesto desabilita backup, AtomicFile e Keystore existem no código, mas ACL/biometria/recuperação e instalação não testadas. Windows: bloqueio msvcrt e hard links precisam de teste em NTFS, ACL explícita e comportamento em FAT/exFAT/OneDrive precisam de definição.

## Critérios de aceitação para Beta
| Bloqueador | Critério objetivo |
|---|---|
| Dependências | ambiente limpo, lock transitivo com hashes, pip check sem erros e auditoria CVE atualizada sem riscos altos/críticos não mitigados |
| Windows | instalação e testes em NTFS; outro usuário sem acesso ao cofre e temporários; falhas previsíveis em volumes não suportados |
| Android | APK compilado; testes Keystore e biometria, cancelamento, mudança de biometria, morte do processo e restauração |
| Interrupções | testes de encerramento forçado em cada fase da gravação e recuperação após reboot, com preservação do original ou versão nova autenticada |
| Concorrência | testes reais multiprocessos Windows/Linux; zero perda silenciosa, bloqueios liberados após término |
| Isolamento | testes instrumentados de saída de rede, DNS, WebRTC, WebSocket, navegação e downloads; nenhuma saída não autorizada; revisão independente |
| Documentos | limites de expansão, parser isolado, testes com arquivos malformados; nenhum temporário sensível residual após falhas controladas |
| Migração | fixtures de cada schema suportado, backup autenticado, comparação de dados, rollback e recusa de versões desconhecidas |
| Privacidade | revisão independente, política de consentimento, exclusão e retenção; dados reais somente após aprovação |

## Evidência de testes
165 testes Python em Linux (7 novos); veja TESTES.txt. Compilação sintática Python e JavaScript. Não houve testes nativos Windows/Android, pentest, teste de queda de energia ou benchmark. A versão continua Alpha; use dados fictícios.
