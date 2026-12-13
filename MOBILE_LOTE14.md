# Lote 14 — transferência seletiva e segurança móvel

## PC (testado em Python)
No diretório do projeto, com o desktop fechado, use:

```
python -m autoform.mobile_sync pair perfil.afa celular.afs ticket.afs --fields nome_completo email cidade cargo competencias
python -m autoform.mobile_sync merge perfil.afa retorno.afs ticket.afs
```
A primeira operação pede senha do cofre (mínimo 12 caracteres) e senha de transferência (mínimo 12). Guarde o ticket no PC: ele é criptografado com a senha do cofre. Envie somente celular.afs ao telefone e informe a senha de transferência por canal separado. Abra o pacote no Flutter, adicione rascunhos e exporte o retorno. A segunda operação exige confirmação SIM, preserva fatos atuais, valida o identificador e conteúdo original do pareamento e cria backup do cofre antes de gravar. A mesclagem é apenas aditiva de rascunhos, com deduplicação por texto; alterações concorrentes do perfil são preservadas. Não é pareamento de identidade de hardware, nem protocolo de rede. Não reutilize tickets antigos para novas sessões; apague-os quando não forem necessários. A revogação centralizada não existe. Pacotes AFS1 antigos continuam disponíveis por meio de autoform.transfer e podem conter todo o perfil.

## Android (código experimental)
Consulte mobile/CONFIGURACAO.md para integrar os fontes Kotlin e o manifesto. A interface utiliza canal nativo para salvar/carregar pacote AFS protegido adicionalmente com AES-GCM do Keystore, mediante BiometricPrompt CryptoObject. A autenticação exige biometria forte; não há fallback silencioso. FLAG_SECURE restringe capturas de tela em Android. O arquivo fica em noBackupFilesDir e é atualizado por AtomicFile. Exporte backups versionados AFS antes de bloquear. O serviço Autofill é apenas um stub que retorna vazio. OCR e compartilhamento de saída são herdados. Não há compartilhamento de entrada, transferência de documentos originais seletiva ou sincronização online. Flutter/Dart/Kotlin não foram compilados por ausência de SDK; a integração nativa é manual e necessita testes. Utilize exclusivamente dados fictícios.
