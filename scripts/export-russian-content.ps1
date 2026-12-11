# Export the import package for the first launch of the Russian edition (run on the local development machine,
# with the database container started by scripts/start-local.ps1):
#   runtime/export/cms-content.sql  product categories (17) + Russian content (23); no accounts, logs, enquiries
#                                  or content of other languages
#   runtime/export/uploads.tgz      the image directory referenced by that content
# The SQL is written to a file inside the container, so Cyrillic text never passes through a PowerShell pipe.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$export = Join-Path $root 'runtime/export'
New-Item -ItemType Directory -Force $export | Out-Null
$compose = @('compose', '--env-file', (Join-Path $root '.env.local'), '-f', (Join-Path $root 'deploy/compose.dev.yml'))
$dump = 'MYSQL_PWD=$MYSQL_PASSWORD mysqldump --no-tablespaces --single-transaction --no-create-info --skip-triggers --replace --default-character-set=utf8mb4 -uhuameilun huameilun'

# Before exporting: the local library must hold the 23 Russian records this edition publishes.
$query = "SELECT (SELECT COUNT(*) FROM cms_category), (SELECT COUNT(*) FROM cms_content WHERE locale='ru'), (SELECT COUNT(DISTINCT kind, slug) FROM cms_content WHERE locale='ru')"
$counts = & docker @compose exec -T mysql sh -c "MYSQL_PWD=`$MYSQL_PASSWORD mysql -N -uhuameilun huameilun -e \`"$query\`""
if ($LASTEXITCODE -ne 0) { throw 'Cannot reach the local database container. Run scripts/start-local.ps1 first.' }
$categories, $russian, $distinct = ($counts -split '\s+')
if ($russian -ne '23' -or $distinct -ne '23' -or [int]$categories -lt 17) {
    throw "The Russian content in the local database is incomplete (categories $categories, Russian records $russian). Run: python scripts/import-localized-content.py"
}

& docker @compose exec -T mysql sh -c "$dump cms_category > /tmp/cms-category.sql"
if ($LASTEXITCODE -ne 0) { throw 'Exporting the product categories failed.' }
# Inner double quotes are escaped for the command line; MySQL needs the quoted literal ('ru'), or it reads a column name.
& docker @compose exec -T mysql sh -c ($dump + ' --where=\"locale=''ru''\" cms_content > /tmp/cms-content-ru.sql')
if ($LASTEXITCODE -ne 0) { throw 'Exporting the Russian content failed.' }
$categoryFile = Join-Path $export 'cms-category.sql'
$contentFile = Join-Path $export 'cms-content-ru.sql'
& docker cp huameilun-dev-mysql-1:/tmp/cms-category.sql $categoryFile
& docker cp huameilun-dev-mysql-1:/tmp/cms-content-ru.sql $contentFile
& docker @compose exec -T mysql rm /tmp/cms-category.sql /tmp/cms-content-ru.sql

# Join both dumps into the file name deploy.sh reads; the bytes are kept as written by mysqldump.
$bytes = [IO.File]::ReadAllBytes($categoryFile) + [IO.File]::ReadAllBytes($contentFile)
$text = [Text.Encoding]::UTF8.GetString($bytes)
if (-not $text.Contains('REPLACE INTO `cms_category`') -or -not $text.Contains('REPLACE INTO `cms_content`')) { throw 'The exported SQL is incomplete.' }
# Rows look like (178,'product','ru',...; the locale must be ru in every one of them and there must be 23.
$other = [regex]::Matches($text, "\(\d+,'(product|news|case)','(?!ru')[^']+'").Count
if ($other -gt 0) { throw "The export contains $other records of other languages." }
if ([regex]::Matches($text, "\(\d+,'(product|news|case)','ru',").Count -ne 23) { throw 'The export does not contain exactly 23 Russian records.' }
[IO.File]::WriteAllBytes((Join-Path $export 'cms-content.sql'), $bytes)
Remove-Item $categoryFile, $contentFile

$uploads = Join-Path $root 'runtime/uploads'
if (-not (Test-Path -LiteralPath $uploads)) { throw "The image directory is missing: $uploads" }
# Relative paths from the project root: both the Windows tar and the tar shipped with Git handle them.
Push-Location $root
try { & tar -czf runtime\export\uploads.tgz -C runtime uploads } finally { Pop-Location }
if ($LASTEXITCODE -ne 0) { throw 'Packing the image directory failed.' }

Get-ChildItem $export | Select-Object Name, @{n='MB'; e = { [math]::Round($_.Length / 1MB, 2) }} | Format-Table -AutoSize
Write-Host "Exported $categories categories and $russian Russian records. Upload both files to the server's import/ directory; deploy.sh imports them."
