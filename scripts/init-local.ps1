$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$envPath = Join-Path $root '.env.local'
if (Test-Path -LiteralPath $envPath) { Write-Host '.env.local already exists; no secrets changed.'; exit 0 }
function New-Secret { return [Convert]::ToHexString([System.Security.Cryptography.RandomNumberGenerator]::GetBytes(32)).ToLowerInvariant() }
$settings = @(
  "HML_DB_ROOT_PASSWORD=$(New-Secret)"
  "HML_DB_PASSWORD=$(New-Secret)"
  "HML_REDIS_PASSWORD=$(New-Secret)"
  "HML_TOKEN_SECRET=$(New-Secret)"
  "HML_UPLOAD_PATH=$($root.Replace('\','/'))/runtime/uploads"
)
[System.IO.File]::WriteAllLines($envPath,$settings,[System.Text.UTF8Encoding]::new($false))
Write-Host 'Created ignored .env.local. Never commit this file.'
