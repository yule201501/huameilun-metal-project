param([string]$NodePath = '')
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$registry = Join-Path $root 'runtime/processes.json'
if (Test-Path -LiteralPath $registry) { throw 'Local process registry exists. Run scripts/stop-local.ps1 before starting again.' }
if (!$NodePath) {
    $localNode = Join-Path $root 'runtime/node-path.txt'
    $NodePath = if (Test-Path -LiteralPath $localNode) { (Get-Content -LiteralPath $localNode -Raw).Trim() } else { (Get-Command node).Source }
}
$nodeVersion = [version]((& $NodePath --version).Trim().TrimStart('v'))
$supported = ($nodeVersion.Major -eq 22 -and $nodeVersion -ge [version]'22.22.3') -or ($nodeVersion.Major -eq 24 -and $nodeVersion -ge [version]'24.15.0') -or $nodeVersion.Major -ge 26
if (!$supported) { throw "Node $nodeVersion is unsupported. Pass -NodePath with a Node 24.15+ executable." }
foreach ($port in @(3000,5173,8081)) {
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) { throw "Port $port is occupied. Stop that service or adjust the project configuration." }
}
$jar = Join-Path $root 'backend/ruoyi-admin/target/ruoyi-admin.jar'
foreach ($required in @('.env.local','runtime/admin-credentials.txt','frontend/site/node_modules/@nuxt/cli/bin/nuxi.mjs','frontend/admin/node_modules/vite/bin/vite.js')) {
    if (!(Test-Path -LiteralPath (Join-Path $root $required))) { throw "Missing $required. Follow first-run setup in README.md." }
}
if (!(Test-Path -LiteralPath $jar)) { throw 'Build backend first: cd backend; mvn -B -DskipTests package' }
Get-Content -LiteralPath (Join-Path $root '.env.local') | ForEach-Object {
    if ($_ -match '^([^#=]+)=(.*)$') { [Environment]::SetEnvironmentVariable($matches[1],$matches[2],'Process') }
}
$env:Path = (Split-Path $NodePath -Parent) + ';' + $env:Path
docker compose --env-file (Join-Path $root '.env.local') -f (Join-Path $root 'deploy/compose.dev.yml') up -d --wait --wait-timeout 120
if ($LASTEXITCODE -ne 0) { throw 'Local database/cache startup failed.' }
$entries = @()
function Start-LocalService([string]$name,[string]$binary,[string[]]$arguments,[string]$directory) {
    $process = Start-Process -FilePath $binary -ArgumentList $arguments -WorkingDirectory $directory -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $root "runtime/$name.stdout.log") -RedirectStandardError (Join-Path $root "runtime/$name.stderr.log")
    return @{ name=$name; pid=$process.Id; startedTicks=$process.StartTime.ToUniversalTime().Ticks }
}
try {
    $entries += Start-LocalService 'backend' (Get-Command java).Source @('-Xms128m','-Xmx512m','-Dfile.encoding=UTF-8','-jar',('"'+$jar+'"')) (Join-Path $root 'backend')
    $entries += Start-LocalService 'site' $NodePath @('--max-old-space-size=768',('"'+(Join-Path $root 'frontend/site/node_modules/@nuxt/cli/bin/nuxi.mjs')+'"'),'dev','--host','127.0.0.1','--port','3000') (Join-Path $root 'frontend/site')
    $entries += Start-LocalService 'admin' $NodePath @('--max-old-space-size=768',('"'+(Join-Path $root 'frontend/admin/node_modules/vite/bin/vite.js')+'"'),'--host','127.0.0.1','--port','5173') (Join-Path $root 'frontend/admin')
} finally {
    if ($entries.Count) { $entries | ConvertTo-Json | Set-Content -LiteralPath $registry -Encoding utf8 }
}
Write-Host 'Started local development processes. Startup may take 20-60 seconds.'
Write-Host 'Site: http://127.0.0.1:3000/zh-CN'
Write-Host 'Admin: http://127.0.0.1:5173/admin/'
Write-Host 'Logs: runtime/*.stdout.log and runtime/*.stderr.log'
Write-Host 'Stop: ./scripts/stop-local.ps1'
