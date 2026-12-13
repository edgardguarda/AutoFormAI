# AutoForm AI 1.26 — consolidação corretiva

Base: AutoFormAI-1.26-evoluido.zip, 152 arquivos. Sem novo lote ou mudança de formato criptográfico. Uso experimental com dados fictícios; NO-GO Beta.

## Alterações
- IA: timeout configurável (1–60 segundos por abertura HTTP), orçamento de requisições por instância (32 por padrão). Não equivale a limite monetário ou prazo total; falhas consomem orçamento. Na aba IA, descartar resultado invalida a saída, mas não interrompe necessariamente uma chamada já em execução.
- RAG: corrige deslocamento após espaços iniciais (base zero na linha); inclui SHA-256 do trecho; somente candidatos com relevância lexical/conceitual positiva são enviados para embeddings, mediante consentimento explícito. Hash não autentica a verdade do conteúdo. Sem modelos neurais homologados.
- Documentos: limite acumulado de pixels rasterizados nas páginas PDF que exigem OCR, até 20 milhões; reduz escala ou rejeita. O redimensionamento posterior no OCR pode aumentar o total de pixels processados; não é um limite global de CPU. Teste específico usa PDF real com OCR simulado; suíte anterior inclui OCR real sintético.
- Formulários: amplia bloqueio heurístico de terceiros (supervisor, gestor, responsável, representante, emergência, fiador); memória confirmada tem validade de 365 dias, timestamps inválidos ou futuros não são usados. Expiração exige nova confirmação se não houver regra aplicável. Sem automação externa.
- Carreira: análise apresenta conceitos relacionados à parte, sem aumentar cobertura lexical; empregos usam preferências explícitas como desempate. Não é probabilidade de contratação ou ATS comercial.
- Produtividade: comandos locais 'verificar duplicidades' e 'próximos compromissos' (inclui pendências vencidas conforme o motor existente).
- Sincronização: validação estrita de tipos, versão, hash, chaves do envelope e rascunhos; ticket seletivo não pode conter histórico, registros ou campos fora da lista autorizada. Importação não seletiva rejeita pacote pareado. Mantém AFS1 e criptografia anterior; pacotes antigos não conformes podem ser rejeitados. Dart recebe validação adicional e teste atualizado, não executado.
- Diagnóstico: distingue OCR com idiomas disponíveis de mera presença do executável, e presença do Chromium gerenciado pelo Playwright da presença do Chromium do sistema. Não instala nada nem consulta serviços.
- Interface: botão de descarte na aba IA e novos comandos na aba produtividade; sem redesenho integral. Instalação: verificação preflight, pins e YAML repetida, scripts anteriores preservados.

## Evidências e limites
Consulte TESTES_CONSOLIDACAO.txt, GUI_CONSOLIDACAO.txt, DIAGNOSTICO_CONSOLIDACAO.json, DEPENDENCIAS_CONSOLIDACAO.json e PIP_CHECK_CONSOLIDACAO.txt. Testes Linux com Python 3.13.5; Tk real com display virtual, diálogos simulados. 15/15 pins correspondem ao ambiente. pip check detecta MoviePy/Pillow no ambiente compartilhado (MoviePy não é dependência direta do projeto). YAML lido, não executado. Sem Flutter, Dart, ADB, Gradle, PyInstaller, ISCC, Ollama ou pip-audit; nenhum instalador gerado, nenhum modelo/serviço externo consultado. Chromium do sistema presente; Chromium gerenciado pelo Playwright ausente. Não houve auditoria CVE atualizada ou independente.

## Pendências
Compilação e testes Windows/Android; validação de ACL e Keystore, isolamento de rede independente, auditoria de dependências e hashes transitivos, assinatura, testes reais de APIs/OAuth/modelos, interoperabilidade PC–Android, acessibilidade e testes prolongados. Também permanecem lacunas de código: OCR de perspectiva/manuscritos/tabelas, embeddings neurais avaliados, geração livre com verificação, formulários externos autorizados e Shadow DOM/iframes, Autofill Android efetivo, sincronização em rede, gestão de dispositivos, retenção e limpeza de temporários. Sem garantia de exaustividade; não usar dados pessoais reais.

## Reprodução
Na raiz: `python -m unittest discover -s tests -v`; `python distribution/preflight.py`; `python distribution/check_environment.py`; `python -m autoform.doctor`. Linux com Xvfb: `PYTHONPATH=. xvfb-run -a python distribution/SMOKE_GUI.py`. Para build nativo consulte distribution/README.md e BUILD_LOTE23.md; pipeline não executado nesta revisão.
