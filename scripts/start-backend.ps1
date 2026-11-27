$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
Get-Content -LiteralPath (Join-Path $root '.env.local') | ForEach-Object {
  if ($_ -match '^([^#=]+)=(.*)$') { [Environment]::SetEnvironmentVariable($matches[1],$matches[2],'Process') }
}
Set-Location (Join-Path $root 'backend')
java '-Xms128m' '-Xmx512m' '-Dfile.encoding=UTF-8' -jar ruoyi-admin/target/ruoyi-admin.jar
