#!/bin/sh
# Stop the app and its database. Saved data stays in the database volume.
set -eu
repo_root=$(CDPATH= cd "$(dirname "$0")/.." && pwd)
docker compose --project-directory "$repo_root" down --remove-orphans
