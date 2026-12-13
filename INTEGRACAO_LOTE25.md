# Lote 25 — validação operacional (1.25.0-alpha)

Base: ZIP Lote 24, 126 arquivos, CRC íntegro; todos preservados por nome.

## Resultados
- Native Messaging: subprocesso Python real, framing binário e ping; não é execução da extensão Chrome/Edge. Novo teste de JSON profundamente aninhado: rejeição sem terminar o host.
- Greenhouse, Lever, Ashby: tentativas reais via cliente GET, identificador anthropic apenas como hipótese de teste; todas falharam com URLError. DNS Greenhouse indisponível. Não se comprovou existência dos boards nem resposta das APIs. Nenhum perfil enviado.
- Ollama: executável ausente; OpenAI: nenhuma credencial fornecida. Embeddings de modelo e seleção testados com simuladores. RAG lexical e Chromium local: regressão.
- Google OAuth: PKCE, state, escopo e transporte simulado; nenhum acesso a conta. Gmail/Drive/Agenda continuam sem homologação.
- PC–Android: motor Python testado, sem Flutter/Dart/ADB/Gradle; sem interoperabilidade real.
- CI: YAML lido localmente, sem repositório remoto configurado, sem execução no GitHub. Corrigida busca obrigatória de ISCC no PATH (script já tem fallback). Versões e nomes dos instaladores alinhados. Nenhum binário produzido.
- GUI: smoke Tk real em Linux, 17 abas, navegação, backup, recuperação e bloqueio. Navegação externa e Autofill externo permanecem desativados.

## Diagnóstico reproduzível
Na raiz, com dependências instaladas:

```
python -m autoform.integration_probe local
python -m autoform.integration_probe jobs Greenhouse IDENTIFICADOR --consent
python -m autoform.integration_probe jobs Lever IDENTIFICADOR --consent
python -m autoform.integration_probe jobs Ashby IDENTIFICADOR --consent
python -m autoform.integration_probe model ollama MODELO MODELO_EMBEDDING --consent
python -m autoform.integration_probe model openai MODELO MODELO_EMBEDDING --consent
python -m autoform.integration_probe google gmail --consent
python -m autoform.integration_probe google drive --consent
python -m autoform.integration_probe google calendar --consent
```

Use identificadores válidos de empresas e modelos disponíveis. OpenAI pode cobrar por consultas. O teste de modelo usa apenas textos sintéticos e valida seleção e vetores, não qualidade semântica ampla. Chave e segredo solicitados sem eco; não são gravados pelo diagnóstico. Google exige cliente desktop configurado e consentimento no navegador; o resultado apresenta apenas contagem da primeira página. Não usar dados reais nesta fase. Resultados de APIs são mantidos apenas em memória; erro mostra somente classe da exceção. Consentimento é obrigatório. Testes simulados não constituem prova de conectividade.

## Próximos critérios de aceitação
1. Executar workflow manual em repositório privado; obter logs, EXE/Setup e APK, conferir hashes e instalar em ambientes descartáveis. Corrigir incompatibilidades observadas; sem assinatura de produção ainda.
2. Validar cada API de vagas com board conhecido, resposta 200, normalização e deduplicação; validar cada serviço Google com conta de teste e escopo mínimo; revogar consentimento ao terminar.
3. Validar Ollama e OpenAI com modelos reais e corpus sintético; medir relevância e rejeição de alucinações; não considerar uma resposta bem-sucedida como auditoria de qualidade.
4. Registrar host no Windows e testar Chrome/Edge com página local, sem dados pessoais. Testar intercâmbio AFS PC–Android–PC e conflitos no dispositivo real.
5. Auditoria CVE atualizada, ACL, Keystore, tráfego instrumentado e revisão independente permanecem bloqueadores. Beta: NO-GO. Não ampliar acesso externo antes da homologação de segurança.
