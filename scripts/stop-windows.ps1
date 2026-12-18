# Stop the app and its database. Saved data stays in the database volume.
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
docker compose --project-directory $repoRoot down --remove-orphans
exit $LASTEXITCODE
