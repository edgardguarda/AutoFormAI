# Plano operacional de homologação (sem novos lotes)
| Ordem | Ambiente / responsável | Ação | Evidência de aceitação |
|---|---|---|---|
| 1 | Mantenedor com GitHub privado | Extrair ZIP, incluir .github, enviar somente fonte, Actions > Experimental native builds > Run workflow | Logs completos dos dois jobs; corrigir erros e repetir até produzir artefatos verificáveis |
| 2 | Windows 10/11 limpo | Baixar windows-experimental, verificar hashes, executar Setup em VM descartável, criar cofre sintético, testar OCR, Chromium, backup e desinstalar | EXE inicia, fluxo completo funciona, cofre permanece após desinstalação; logs e versão do SO |
| 3 | Android em dispositivo de teste | Baixar android-debug-experimental, verificar apksigner, instalar APK debug somente em aparelho de teste, exercitar OCR, biometria, bloqueio e AFS | Ciclo PC–Android–PC, cancelamento biométrico, recuperação de chave e nenhuma perda de dados |
| 4 | Segurança independente | Auditar CVEs Python/Dart/Gradle, fixar hashes e commits, SBOM, ACL entre usuários, temporários, kill em cada etapa, tráfego DNS/TCP/UDP/WebRTC | Nenhuma vulnerabilidade alta/crítica sem mitigação, nenhum vazamento não autorizado, recuperação comprovada |
| 5 | Integrações autorizadas | Executar comandos INTEGRACAO_LOTE25.md com modelos locais e contas de teste, boards válidos; validar extensão Chrome/Edge instalada | Respostas reais, escopos mínimos, expiração/revogação, erros 429, sem credenciais nos logs; formulários externos só após autorização e gate 4 |
| 6 | Qualidade e acessibilidade | Medir abertura, OCR, IA, RSS, bateria e p95 em dispositivos alvo, sessão de 8h, testar teclado, NVDA, TalkBack e escala 200% | Limites acordados antes do ensaio, sem travamentos/perda de dados, fluxos críticos acessíveis |
| 7 | Distribuição | Assinar instaladores e APK release, verificar proveniência, licenças, privacidade e atualização/rollback | Assinaturas válidas, checklist P0 fechado e funcionalidades anunciadas homologadas; decisão formal GO |

## Primeiro passo imediato
Crie repositório privado vazio no GitHub, extraia o ZIP e envie a pasta interna inteira como raiz (incluindo .github). Não envie cofres, senhas, tokens ou documentos. Em Actions, execute manualmente o workflow. Baixe logs de falha ou artefatos se passar. Não execute binários não verificados fora de ambiente descartável. Se não houver GitHub, siga BUILD_LOTE23.md em um Windows de teste e em máquina com Flutter/Android SDK. Não há necessidade de novos módulos; o próximo trabalho é corrigir as falhas concretas dos logs.
