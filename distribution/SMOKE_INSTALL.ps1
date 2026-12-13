$ErrorActionPreference = 'Stop'
$setup = (Resolve-Path "$PSScriptRoot/Output/AutoFormAI-Setup-1.26.0-alpha.exe").Path
if ($env:GITHUB_ACTIONS -ne 'true' -or -not $env:RUNNER_TEMP) { throw 'Use somente em runner descartável do GitHub Actions' }
$target = Join-Path $env:RUNNER_TEMP ('AutoForm-' + [guid]::NewGuid())
$p = Start-Process $setup -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART',"/DIR=`"$target`"") -Wait -PassThru
if ($p.ExitCode -ne 0) { throw 'Falha de instalação' }
try {
  $exe = Join-Path $target 'AutoFormAI.exe'
  $p = Start-Process $exe -ArgumentList '--smoke' -PassThru
  if (-not $p.WaitForExit(60000)) { $p.Kill(); throw 'Timeout smoke' }
  if ($p.ExitCode -ne 0) { throw 'Falha smoke' }
} finally {
  $p = Start-Process (Join-Path $target 'unins000.exe') -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART' -Wait -PassThru
  if ($p.ExitCode -ne 0) { throw 'Falha desinstalação' }
}
if (Test-Path (Join-Path $target 'AutoFormAI.exe')) { throw 'Executável permaneceu' }
