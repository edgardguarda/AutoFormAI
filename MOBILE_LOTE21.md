# AutoForm AI 1.21.0 Alpha — Lote 21

## Entrega
Base cumulativa do Lote 20. O pareamento seletivo Python agora reconstrói cada fato por lista explícita de atributos, sem copiar metadados extras, e valida versão e digest do ticket. Tickets continuam sendo arquivos AFS1 autenticados, não identidades de dispositivos. O formato existente foi preservado. Rascunhos continuam aditivos e deduplicados; fatos confirmados não são substituídos.

## Android (código não compilado)
- Tema Material 3 e assistente determinístico: currículo textual básico com campos confirmados; vaga colada vira rascunho, sem busca externa ou mudança automática no cadastro.
- Limite de resolução solicitado ao seletor OCR: 2400 x 2400; não é garantia de limite de memória ou limpeza de cache.
- Verificações de época de sessão antes de chamadas nativas e de compartilhamento; botão de bloqueio mesmo durante operação. A operação nativa ou escrita já iniciada pode terminar. Bloqueio por inatividade de três minutos preservado. Pausa durante operação continua exceção para seletores/biometria; exige revisão.
- Keystore: leitura não gera chave ausente. AES-GCM e biometria forte existentes preservados. A invalidação de chave exige recuperação por backup AFS externo.
- Compartilhamento de pacote criptografado existente preservado. Recebimento via Share Intent não implementado. Autofill permanece com resposta vazia por segurança.
- Testes Dart novos de currículo e vaga escritos, não executados. A interoperabilidade Dart/Python e a compilação Kotlin não foram verificadas.

## Como testar
Siga mobile/CONFIGURACAO.md, gere runners, configure manifesto e Gradle, execute flutter analyze/test e distribution/BUILD_ANDROID.cmd em ambiente apropriado. Não há APK neste ZIP. Use dados fictícios. Para transferência seletiva no PC: `python -m autoform.mobile_sync pair perfil.afa celular.afs ticket.afs --fields nome_completo cargo competencias` e `python -m autoform.mobile_sync merge perfil.afa retorno.afs ticket.afs` (senhas solicitadas). Preserve o ticket no PC.

## Critérios de aceitação ainda não atendidos
1. Compilar APK e instalar em aparelho e emulador suportados, sem falhas de análise/testes.
2. Validar AFS1 nas duas direções, senha incorreta, adulteração, duplicidade e conflito.
3. Exercitar biometria forte, chave invalidada, reinício, falha de escrita, bloqueio durante operações e recuperação externa.
4. Validar temporários de OCR e compartilhamento, permissões e ausência de tráfego inesperado.
5. Implementar consentimento por campo e origem para Autofill e recebimento controlado de documentos; testar antes de habilitar.
6. Implementar identidade/revogação de dispositivos e sincronização de rede com resolução de conflitos, se desejada.
7. Completar carreira, vagas e assistente móvel; testar acessibilidade e desempenho em aparelhos reais.

## Resultado
194 testes Python aprovados em Linux (25,454 s), sem falhas; compilação sintática Python e JavaScript verificadas. Flutter, Dart, Gradle, adb e Android SDK indisponíveis. Nenhum teste nativo ou APK. Classificação Alpha mantida. Não usar dados reais.
