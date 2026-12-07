param([string]$MavenRepository = (Join-Path $HOME '.m2/repository'))
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$credentialPath = Join-Path $root 'runtime/admin-credentials.txt'
if (Test-Path -LiteralPath $credentialPath) { throw 'Admin credentials already initialized. Use RuoYi to change the password.' }
New-Item -ItemType Directory -Force -Path (Join-Path $root 'runtime') | Out-Null
$cryptoJar = Join-Path $MavenRepository 'org/springframework/security/spring-security-crypto/7.1.2/spring-security-crypto-7.1.2.jar'
if (!(Test-Path -LiteralPath $cryptoJar)) { throw 'Build the backend first, or pass the Maven cache path using -MavenRepository.' }
$password = 'Hml!' + [Convert]::ToHexString([System.Security.Cryptography.RandomNumberGenerator]::GetBytes(7)).ToLowerInvariant()
$hash = $password | java --class-path $cryptoJar (Join-Path $PSScriptRoot 'PasswordHash.java')
if ($LASTEXITCODE -ne 0 -or $hash -notmatch '^\$2a\$') { throw 'Password hashing failed' }
$sql = "UPDATE sys_user SET password='$hash',pwd_update_date=NOW() WHERE user_id=1;"
$sql | docker compose --env-file (Join-Path $root '.env.local') -f (Join-Path $root 'deploy/compose.dev.yml') exec -T mysql sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql -uhuameilun huameilun'
if ($LASTEXITCODE -ne 0) { throw 'Database update failed' }
[System.IO.File]::WriteAllLines($credentialPath,@('username=admin',"password=$password"),[System.Text.UTF8Encoding]::new($false))
Write-Host 'Admin password initialized. Credentials: runtime/admin-credentials.txt (ignored by Git).'
