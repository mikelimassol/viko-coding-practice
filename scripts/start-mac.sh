#!/bin/sh
# Build the runner image, then build and start the app and its database, and wait
# until both are healthy.
set -eu
repo_root=$(CDPATH= cd "$(dirname "$0")/.." && pwd)
if [ ! -f "$repo_root/.env" ]; then
  echo "Missing $repo_root/.env. Copy .env.example to .env and fill it in." >&2
  exit 1
fi
docker build --tag coding-practice-runner:latest "$repo_root/runner"
docker compose --project-directory "$repo_root" up --build --detach --wait --remove-orphans
echo "Viko Coding Practice is running at http://localhost:8002"
