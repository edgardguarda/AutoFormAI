# Revisão de finalização — AutoForm AI 1.26 Alpha

Base: AutoFormAI-1.26-atualizado.zip (174 arquivos). Sem novo lote, sem novas dependências.

## Alterações
- Correção projetiva de imagem por quatro cantos explicitamente informados (superior esquerdo, superior direito, inferior direito, inferior esquerdo), integrada ao botão Importar com perspectiva na aba Documentos. Coordenadas em pixels da imagem original sem rotação EXIF; separadas por vírgulas ou espaços (decimais com ponto). Validação de convexidade, limites, geometria degenerada e orçamento de pixels. Original preservado no cofre. Imagens de página única. Não há detecção automática ou seleção visual dos cantos.
- Consentimento estritamente booleano para consulta/importação de vagas, preparação de documentos e transições de status. Strings verdadeiras em Python, como "false", não autorizam a operação.
- Bloqueio adicional de rótulos de credenciais e pagamentos (API key, OTP por extenso, IBAN, validade do cartão etc.). Proteção heurística, não exaustiva.

## Evidências
- 282 testes Python executados, OK, sem skips; 32,890 s. Inclui seis novos testes, um deles com OCR simulado para validar encaminhamento.
- OCR real Tesseract sobre imagem sintética com correção manual: reconheceu Pessoa Exemplo.
- Smoke GUI real Tkinter/Xvfb: OK; 17 abas, backup, recuperação, bloqueio. Não exercitou o novo diálogo manual.
- Preflight, compileall e node --check extension/popup.js: OK.

## Limites e pendências
Sem auditoria CVE atualizada, compilação Windows/Android, execução de pipeline remoto, assinatura digital ou homologação de integrações. Não foram implementados novos recursos Android, sincronização em rede, embeddings neurais reais, redação generativa verificável, busca externa homologada, detecção automática de cantos, manuscritos ou tabelas complexas nesta revisão. A interface de coordenadas é inicial e exige informação manual. A revisão é incremental, não auditoria exaustiva. Usar somente dados fictícios. Próximo marco: compilação real, sem expansão indefinida do escopo.
