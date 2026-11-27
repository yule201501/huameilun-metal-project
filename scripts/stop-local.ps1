param([switch]$WithInfrastructure)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$registry = Join-Path $root 'runtime/processes.json'
if (Test-Path -LiteralPath $registry) {
    $entries = Get-Content -LiteralPath $registry -Raw | ConvertFrom-Json
    foreach ($entry in $entries) {
        $process = Get-Process -Id $entry.pid -ErrorAction SilentlyContinue
        if ($process -and $process.StartTime.ToUniversalTime().Ticks -eq [long]$entry.startedTicks) {
            # PID + creation time prevent stopping an unrelated process after PID reuse.
            # taskkill also stops child Nuxt workers; it never operates on a filesystem path.
            taskkill /PID $entry.pid /T /F | Out-Null
        }
    }
    Remove-Item -LiteralPath $registry
}
if ($WithInfrastructure) {
    docker compose --env-file (Join-Path $root '.env.local') -f (Join-Path $root 'deploy/compose.dev.yml') stop
}
Write-Host 'Local application processes stopped. Data and uploads retained.'
