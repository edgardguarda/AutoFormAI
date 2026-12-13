param([Parameter(Mandatory=$true)][string]$ExtensionId,[Parameter(Mandatory=$true)][string]$HostExe)
$ErrorActionPreference='Stop'
if ($ExtensionId -cnotmatch '^[a-p]{32}$') { throw 'ID de extensão inválido' }
$exe=(Resolve-Path -LiteralPath $HostExe).Path
if ([IO.Path]::GetExtension($exe) -ne '.exe') { throw 'Informe o executável do host' }
$dir=Join-Path $env:LOCALAPPDATA 'AutoFormAI\NativeMessaging'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$manifest=Join-Path $dir 'com.autoformai.bridge.json'
$obj=@{name='com.autoformai.bridge';description='AutoForm AI metadata bridge';path=$exe;type='stdio';allowed_origins=@("chrome-extension://$ExtensionId/")}
[IO.File]::WriteAllText($manifest,($obj|ConvertTo-Json),[Text.UTF8Encoding]::new($false))
foreach ($base in @('HKCU:\Software\Google\Chrome\NativeMessagingHosts','HKCU:\Software\Microsoft\Edge\NativeMessagingHosts')) {
 $key=Join-Path $base 'com.autoformai.bridge'; New-Item -Force -Path $key | Out-Null; Set-Item -Path $key -Value $manifest
}
