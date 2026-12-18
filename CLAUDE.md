# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A local-first Python coding interview practice app for the owner's senior Python interview prep. `AGENTS.md` imports this file.

`PLAN.md`, included below, holds the spec (§1–16) and the phased implementation checklist. Tick the checkboxes as work is done, and keep the spec in sync when a decision changes.

## Development process

Follow the development process and the rules for keeping this file up to date in the user-level `~/.claude/CLAUDE.md`. The Python backend will be `backend/`, and one Jira ticket and PR covers each PLAN.md phase.

**Jira project:** VCP on mikelimassol.atlassian.net (board: VCP board). Tickets are labelled `v1`, `v2` or `v3`; the phase-to-ticket mapping is in the status table below. Phase 12's setup and batches A–F are subtasks VCP-12 to VCP-18.

## Implementation status

The foundation is built (Phase 1): `backend/` (app factory, health check, all five tables and their migration), `frontend/` (a static Next.js shell), the Docker stack and the start and stop scripts. Accounts are built (Phase 2, VCP-3, PR #9): email and password sign-up that closes after the first user, sign-in with a failed-attempt limit, DB-backed sessions, `/login/` and `/signup/`, the signed-out redirect, and `python -m cli reset-password`. The Run and Submit backend is built (Phase 3, VCP-4, PR #10): the exercise catalog, the exercises, attempts and runner API, the `runner/` harness image and the Docker sandbox behind `docker-proxy`. The library and workspace UI are built (Phase 4, VCP-19, PR #12): filters and a grouped view at `/`, and at `/problem/?slug=` the prompt, editor, results, autosave, Show solution and a basic Attempts tab, with a Playwright suite in `e2e/`. The first 8 original exercises and the tools for writing more are built (Phase 10, VCP-20, PR #14, done before Phase 5). `exercises/` also holds 51 MIT-licensed Exercism exercises imported by `scripts/import_exercism.py` (PLAN.md §12). The GitHub repository is `mikelimassol/viko-coding-practice`; the Jira project is VCP.

| Version | Phase | Goal | Ticket | Status | PR |
|---|---|---|---|---|---|
| v1 | 0 | Project setup, `.env.example`, `.claude/` rules and skill, 51 Exercism exercises | VCP-1 | Merged | #1, #2, #3, #5, #7, #8 |
| v1 | 1 | Foundation: backend, PostgreSQL + Alembic, Next.js shell, Docker, scripts | VCP-2 | Merged | #6 |
| v1 | 2 | Accounts: sign-up (closes after the first user), sign-in, sessions | VCP-3 | Merged | #9 |
| v1 | 3 | Run and Submit backend: `binary-search` end to end through the API, sandbox, judge, `exports` rename | VCP-4 | Merged | #10 |
| v1 | 4 | Library and workspace UI, Show solution button, Playwright and the exercise page check | VCP-19 | Merged | #12 |
| v2 | 10 | 8 core pattern exercises (heaps, intervals, graphs, sliding window, two pointers) and the authoring scripts | VCP-20 | In review | #14 |
| v1 | 5 | Sandbox hardening and limits | VCP-5 | Not started | – |
| v1 | 6 | AI tutor (toolbar button; greyed out with a warning popup when `LLM_API_KEY` is unset) | VCP-6 | Not started | – |
| v1 | 7 | Attempt history: Attempts tab and `/submissions/` page | VCP-7 | Not started | – |
| v1 | 8 | Timed test mode: your own time limit, no tutor or solution, best time per exercise | VCP-21 | Not started | – |
| v1 | 9 | E2E verification and README (v1 release) | VCP-10 | Not started | – |
| v2 | 11 | Class-based exercises: script cases, about 37 more Exercism exercises | VCP-8 | Not started | – |
| v3 | 12 | 52 more original pattern exercises in 6 batches (subtasks VCP-12 to VCP-18) | VCP-11 | Not started | – |
| v3 | 13 | 42 original exercises for the NeetCode 150 techniques still missing, in 6 groups | VCP-22 | Not started | – |

VCP-9 (the six seed exercises) was closed without doing: they were dropped as too advanced, and v1 ships with the 51 imported exercises. The 8 core pattern exercises in VCP-20 are different ones, moved up from v3.

## Commands

`scripts/start-mac.sh` builds and starts the stack on http://localhost:8002, and `scripts/stop-mac.sh` stops it (linux and windows versions sit beside them).

Backend, from `backend/` (integration and sandbox tests need Docker):

```bash
uv run --locked ruff check . && uv run --locked ruff format --check . && uv run --locked mypy
uv run --locked pytest -m "not integration and not sandbox"
uv run --locked pytest -m integration
uv run --locked pytest -m sandbox   # builds the runner image itself
```

End to end, from anywhere (needs Docker, and `npm ci` in `e2e/` once): `e2e/run.sh`, or `e2e/run.sh workspace.spec` or `e2e/run.sh exercise-pages --grep two-bucket` for a part. Filters match the full path, so a bare `workspace` matches every test. Screenshots of every exercise go to `e2e/screenshots/`.

Frontend, from `frontend/`: `npm run lint`, `npm run test`, `npm run build`. For `npm run dev`, set `CORS_ORIGINS=http://localhost:3000` in `.env`, restart the stack, and run it with `NEXT_PUBLIC_API_BASE=http://localhost:8002`.

## Decisions and local setup

- **GitHub Actions** (PR #4): `claude-code-review.yml` reviews every PR on open and on each push, and `claude.yml` answers `@claude` mentions.
- **Docker build context:** the repo root, trimmed by `.dockerignore` to `backend/` (without tests), `exercises/` and `frontend/`. A new top-level folder is sent to the build unless it is added there.
- **Database:** PostgreSQL 17 with SQLAlchemy 2.x and Alembic. Integration tests run against real PostgreSQL through testcontainers; unit and API tests use no database.
- **Reference project:** the app factory, sessions, migrations setup, Docker files and scripts follow `viko-prelegal` (`~/Workspace/projects/viko-prelegal`).
- **Frontend:** a Next.js static export served by FastAPI, styled with Tailwind 4, with the source in `frontend/src/`. TypeScript stays on 6.0.x until `eslint-config-next` supports 7.
- **Health check:** `/api/health` queries the database and returns 503 when it is down, so the `app` container turns unhealthy with it.
- **Node image:** Docker Hub can lag behind Node releases, so check that a `node:` tag exists before raising it in the `Dockerfile`.
- **`.env`:** `LLM_API_KEY` is the OpenAI key copied from `viko-prelegal/.env`. `POSTGRES_PASSWORD` is a fresh random hex value, so it is safe in a URL.
- **Accounts** (2026-12-17): email and password with DB-backed sessions, modelled on `viko-prelegal`'s VIKO-7. The owner is the only user for now, so sign-up closes once the first account exists (`ALLOW_SIGNUP=true` reopens it), only failed sign-ins are rate limited, and password reset is a CLI command. Every run and submit is stored, and the history shows only submits by default.
- **Exercises** (2026-12-17): no LeetCode or NeetCode content, because of copyright and LeetCode's terms. VCP-22 uses the NeetCode 150 only as a checklist of techniques, never its text, code or tests. 51 Exercism Python exercises (MIT) are imported by `scripts/import_exercism.py`, which parses the track's tests with `ast` and never runs the clone. Keep `exercises/LICENSE-exercism`. The sandbox suite checks that every reference solution is accepted and every starter rejected. The system `python3` is 3.9, so the script keeps `from __future__ import annotations`.
- **Accounts as built** (VCP-3): a port of `viko-prelegal`'s auth without names, address limits or the Secure cookie (the app is plain HTTP on localhost).
  - Protected feature routers go in the `protected` list in `backend/api/__init__.py`, and a test fails if an `/api` route outside health and auth lacks `get_current_user`.
  - The sign-up lock (`pg_advisory_xact_lock`) makes every sign-up wait its turn, so there is no separate handling for two sign-ups racing on one email.
  - The failed sign-in limiter reserves a slot before the Argon2 check and gives it back on success, so parallel guesses can't overshoot 10. Its state is in-process and swept once per window.
  - Signing in or up ends the browser's previous session.
- **Verifying on a fresh volume without touching yours:** run a second compose project with its own port, using an override file with `ports: !override ["127.0.0.1:8012:8000"]` and `-p <name>`, then `down --volumes` on that project only. `docker compose exec -T app python -m cli reset-password <email>` reads the two passwords from stdin when piped (with a getpass warning).
- **Frontend tests:** `next/link` drops the trailing slash outside a Next build, so tests match `href` with `/^\/login\/?$/`. There is no `user-event`; tests use `fireEvent`.
- **Port `127.0.0.1:8002`**, because 8000 is taken by `viko-prelegal` and `pm-app-1`.
- **LLM:** LiteLLM with `model="openai/<LLM_MODEL>"`, `api_base=LLM_BASE_URL` and `api_key=LLM_API_KEY`, so any OpenAI-compatible provider works, OpenRouter included. An empty key disables the tutor only.
- **Plan review** (2026-12-17): the old Phase 3 was split into a backend (VCP-4) and a UI ticket (VCP-19), and later phases were renumbered. All container settings ship with the first sandbox run. The harness stops at the first timeout, and queue time never counts toward a limit.
- **Timed test mode** (2026-12-17): its own ticket (VCP-21) after attempt history, because it needs stored results. Practice without a clock stays the default.
- **Two kinds of full solution:** **Show solution** in the workspace shows the stored `solution.py` and works without the tutor. "Ask AI for a full solution" in the tutor drawer is written by the LLM.
- **Sandbox:** the app reaches Docker through a `docker-proxy` compose service and never mounts the socket itself. Expected outputs never enter the sandbox, and comparison happens in the app (PLAN.md §5).
- **Sandbox stdin** (VCP-4): the payload goes in by attaching before the start (`create_container(stdin_open=True, tty=False)`, `attach_socket(params={"stdin": 1, "stream": 1})`, `start`, `sendall`, `shutdown(SHUT_WR)`), both directly and through `docker-proxy`. Ulimits and labels need the low-level `create_host_config` and `create_container`. Docker Desktop for Mac has no `/var/run/docker.sock` on the host, so the sandbox suite takes `DOCKER_HOST` from `docker context inspect`.
- **Run and Submit as built** (VCP-4): `sample_results` is `json`, because `jsonb` re-sorts keys and loses the argument order. A run never overwrites a draft saved after its request arrived. The harness runs the code as a registered `solution` module, because dataclasses look it up in `sys.modules`.
- **Library and workspace as built** (VCP-19, 2026-12-18):
  - Autosave is `DraftSaver` in `frontend/src/lib/autosave.ts`, a class outside React. Run and Submit go through its `judge`, which waits for a save in flight, because the server stores judged code as the draft. The arrival time of a Run is taken before the runner check, so a draft saved during a slow check is kept.
  - One `Results` component shows both a fresh result and a stored attempt, because both are the same API shape.
  - `Button` uses `aria-disabled` instead of `disabled`, so it keeps the focus while it is off. Tests check that attribute.
  - Patterns come from the `CURATED` table in `scripts/import_exercism.py`. `book-store` fits two patterns and is under `dp-1d`.
  - The images in `killer-sudoku-helper` load from assets.exercism.org. The e2e suite replaces them, so it needs no network.
- **Playwright** is pinned to 1.65.1, which uses the Chromium build already cached on this machine (1255). Raising it needs `npx playwright install chromium`. Each test signs up its own user, so tests share no state.
- **Original exercises** (VCP-20, 2026-12-18): the README has the workflow. The tools are the `backend/authoring/` package, one small file per job, behind `scripts/new_exercise.py` and `scripts/build_cases.py`.
  - All the author's code runs in the sandbox, `generate.py` included, with the slug as its seed. The expected values come from `solution.py`.
  - `order` is the pattern's position in the `Pattern` list (1 to 18), so originals sort by pattern ahead of the imported exercises, which start at 100.
  - Each has an easy-to-miss rule, exactly one correct answer, and a large hidden case that a slow solution times out on. Choose a size or limit that puts `brute.py` at 3 times the limit or more, because a faster machine narrows the margin.
  - The catalog requires 8 hidden cases when `source` is null, so `write_exercise` in the tests has a source by default.
  - Results of one run share 512 KB, so large cases should not return large values.
- **Migration names:** pass constraint names through `op.f()`, or the naming convention adds its `ck_<table>_` prefix twice. `alembic check` does not notice, so the tests compare the exact name.
- **Deferred from VCP-4:**
  - To VCP-5: user code can write result lines straight to fd 3 (it can't learn the expected outputs, so it only fools the owner), a container log size limit, cleanup of orphaned containers by label, and a send timeout on the attached socket. The syntax check compiles in the app, where deeply nested `try/finally` can use over 1 GB, so it needs a memory bound. Creating the first Docker client holds the sandbox lock across a network call, so a hung Docker queues requests.
  - Not planned: ruff's `D` rules, and ruff and mypy on `runner/`; both are a repo-wide change of their own.
  - Kept on purpose: a broken pipe while sending the payload is a 503, because the harness reads all its input before any user code runs.

@PLAN.md
