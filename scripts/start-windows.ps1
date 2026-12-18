# Build the runner image, then build and start the app and its database, and wait
# until both are healthy.
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $repoRoot '.env'))) {
    [Console]::Error.WriteLine("Missing $repoRoot\.env. Copy .env.example to .env and fill it in.")
    exit 1
}
docker build --tag coding-practice-runner:latest (Join-Path $repoRoot 'runner')
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
docker compose --project-directory $repoRoot up --build --detach --wait --remove-orphans
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host 'Viko Coding Practice is running at http://localhost:8002'
