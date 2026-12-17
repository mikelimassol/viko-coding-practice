# Build and start the app and its database, then wait until both are healthy.
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $repoRoot '.env'))) {
    [Console]::Error.WriteLine("Missing $repoRoot\.env. Copy .env.example to .env and fill it in.")
    exit 1
}
docker compose --project-directory $repoRoot up --build --detach --wait
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host 'Viko Coding Practice is running at http://localhost:8002'
