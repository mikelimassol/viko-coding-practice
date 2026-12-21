#!/bin/sh
# Run the Playwright suite against a throwaway copy of the app: its own compose project,
# port and volume, all removed at the end, so the real app's data is never touched.
# Arguments go to Playwright, for example: e2e/run.sh exercise-pages --grep two-bucket
set -eu
e2e=$(CDPATH= cd "$(dirname "$0")" && pwd)
repo_root=$(dirname "$e2e")

# Every test signs up its own user, so sign-up stays open. These values replace .env.
# The tutor stays off, so the suite never calls a provider, even with a key in the shell.
export POSTGRES_USER=e2e POSTGRES_PASSWORD=e2e POSTGRES_DB=e2e ALLOW_SIGNUP=true CORS_ORIGINS= LLM_API_KEY=

stack() {
  docker compose --project-name coding-practice-e2e --project-directory "$repo_root" --env-file /dev/null \
    --file "$repo_root/compose.yaml" --file "$e2e/compose.e2e.yaml" "$@"
}
trap 'stack down --volumes' EXIT
trap 'exit 130' INT TERM

stack down --volumes
docker build --tag coding-practice-runner:latest "$repo_root/runner"
stack up --build --detach --wait
cd "$e2e"
npx playwright test "$@"
