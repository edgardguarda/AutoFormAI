# Lote 19 — integração experimental 1.9.0 Alpha

## Instalação e teste da ponte no Windows (não homologados)
1. Execute INICIAR.cmd para preparar o ambiente. Instale PyInstaller conforme distribution/README.md.
2. Execute distribution/BUILD_NATIVE.cmd. O resultado esperado é dist/AutoFormNative.exe.
3. Carregue a pasta extension como extensão sem compactação em Chrome ou Edge; copie seu ID.
4. No PowerShell, execute `./distribution/REGISTER_NATIVE.ps1 -ExtensionId ID_DA_EXTENSAO -HostExe ./dist/AutoFormNative.exe`.
5. Sirva examples em localhost com `python -m http.server 8000 --bind 127.0.0.1 --directory examples` e abra o formulário fictício. Clique na extensão. O host retorna contagem, obrigatoriedade e hash de metadados. Não retorna valores pessoais.
6. Caso IDs de Chrome e Edge sejam diferentes, registre a extensão de teste desejada; o script atual substitui o manifesto anterior. Remova as chaves HKCU Software\\Google\\Chrome\\NativeMessagingHosts\\com.autoformai.bridge e HKCU Software\\Microsoft\\Edge\\NativeMessagingHosts\\com.autoformai.bridge e o manifesto em LOCALAPPDATA/AutoFormAI/NativeMessaging para desregistrar.

Referências: https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging e https://learn.microsoft.com/en-us/microsoft-edge/extensions/developer-guide/native-messaging.

## Escopo de segurança
Protocolo stdio com tamanho máximo de 64 KiB, JSON estrito, dois comandos, até 300 campos e origem loopback. Sem valores, arquivos, senhas, acesso ao cofre ou execução de comandos no host. Origem declarada não é autenticação independente; a lista de IDs do manifesto é aplicada pelo navegador. A extensão tem permissão activeTab, scripting e nativeMessaging. O hash é apenas dos tipos e obrigatoriedade, não identifica cada campo de forma única. O host não é um serviço de preenchimento. A aba web Playwright permanece offline e usa fixtures confiáveis. Não há garantia de isolamento no nível do SO. Anexos do cofre são selecionados explicitamente, verificados por SHA-256 e enviados em memória ao navegador de teste; não constituem envio ao empregador. Formato é verificado por extensão/MIME inferido, não análise de conteúdo. IA permanece assistida por regras/seleção de evidências.

## Compatibilidade
- Greenhouse, Lever, Ashby: conectores GET anteriores preservados; JSON estrito adicionado. Testes de normalização com amostras, nenhuma chamada real nesta execução. Não homologados.
- LinkedIn e Indeed: assistência externa apenas.
- Gupy, Catho, InfoJobs, Vagas.com.br, Workday e demais: catálogo preservado, automação externa bloqueada.
- Chrome/Edge: código de ponte e registro preparado; teste de protocolo em Python e sintaxe JS, não teste ponta a ponta.
- Calendários, listas ARIA, múltiplas etapas, associação de campos, permissões, relatórios e memória: testes cumulativos locais anteriores preservados.

## Aceitação pendente
Compilar host no Windows; verificar registro, origem do chamador, comunicação em ambos navegadores; testar tráfego com dados fictícios; verificar APIs reais por empresa e limites de uso; homologar componentes por plataforma; implementar transferência de valores com autorização contextual e proteção contra alteração de página; auditar dependências e isolamento. Nenhuma submissão automática. Não utilizar dados pessoais reais.
