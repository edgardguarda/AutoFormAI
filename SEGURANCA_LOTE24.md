# Lote 24 — auditoria interna e critérios de aceitação

Versão 1.24.0-alpha. Revisão dirigida, não auditoria independente.

## Alterações
- Lock do cofre rejeita links simbólicos finais, arquivos não regulares e hard links no arquivo de lock; em POSIX exige proprietário atual e ausência de permissões de grupo/outros. Não protege contra troca de diretórios ancestrais por adversário local.
- Criação do cofre usa publicação sem sobrescrita; atualizações mantêm revisão otimista e substituição atômica. Encerramento antes da publicação preserva o original, mas pode deixar temporários.
- Android: leitura via AtomicFile considera arquivos auxiliares de recuperação; não cria nova chave se houver dados armazenados. Código não compilado.
- CI: execução manual, checkout sem persistir credenciais, permissão contents: read preservada. Ações continuam referenciadas por tags mutáveis; dependências fixadas por versão, não por hashes completos.
- Navegador: mantido offline, bloqueio de WebSocket e service workers, navegação externa desativada; não constitui sandbox de rede independente.
- Consentimento: controles anteriores preservados; sem homologação de transmissão externa.

## Dependências
pip-audit indisponível; nenhuma conclusão CVE. pip check encontrou conflito MoviePy/Pillow no ambiente compartilhado (MoviePy não pertence ao projeto). Não representa validação de ambiente limpo.

## Critérios de aceitação ainda abertos
| Área | Evidência necessária |
|---|---|
| CVE e cadeia de fornecimento | auditoria atualizada de dependências Python, Dart, Gradle e ações; versões imutáveis, hashes e ausência de riscos altos/críticos sem mitigação |
| Windows | testar ACL com duas contas distintas, NTFS, reparse points, instalação e desinstalação sem perda de dados |
| Android | compilar APK e testar biometria, perda de chave, AtomicFile, interrupções e restauração em dispositivo |
| Rede | monitor externo de DNS, TCP, UDP e WebRTC com dados sintéticos; nenhuma transmissão não autorizada |
| Temporários | interromper cada etapa de exportação e testar limpeza segura; exportações continuam em texto claro |
| Concorrência e recuperação | repetir cenários multiprocessos em Windows e Linux, falhas em cada etapa e restauração de backups autenticados |
| Privacidade | revisar consentimentos, revogação, retenção, exclusão e minimização com auditor independente |
| Distribuição | CI real, binários executados, assinatura e verificação de proveniência |

Decisão: NO-GO Beta. Usar somente dados fictícios. Não houve compilação nativa, auditoria CVE atualizada ou execução de CI.
