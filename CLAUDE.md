# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A local-first Python coding interview practice app for the owner's senior Python interview prep. `AGENTS.md` imports this file.

`PLAN.md`, included below, holds the spec (§1–15) and the phased implementation checklist. Tick the checkboxes as work is done, and keep the spec in sync when a decision changes.

## Development process

Follow the development process and the rules for keeping this file up to date in the user-level `~/.claude/CLAUDE.md`. The Python backend will be `backend/`, and one Jira ticket and PR covers each PLAN.md phase.

**Jira project:** VCP on mikelimassol.atlassian.net (board: VCP board). Tickets are labelled `v1`, `v2` or `v3`; the phase-to-ticket mapping is in the status table below. Phase 9's setup and batches A–F are subtasks VCP-12 to VCP-18.

## Implementation status

No application code yet. Phase 0 was merged in PR #1, except `.gitattributes` and `.dockerignore`: `.gitignore` (copied from `viko-prelegal`), `.env.example`, `.env`, `.claude/rules/database.md`, `.claude/rules/python-api-conventions.md` and `.claude/skills/openai/SKILL.md` exist. `exercises/` holds 51 MIT-licensed Exercism exercises imported by `scripts/import_exercism.py` (PLAN.md §12). The GitHub repository is `mikelimassol/viko-coding-practice`; the Jira project is VCP. Add the build, lint and test commands here once they exist (the planned ones are in PLAN.md §15).

| Version | Phase | Goal | Ticket | Status | PR |
|---|---|---|---|---|---|
| v1 | 0 | Project setup, `.env.example`, `.claude/` rules and skill, 51 Exercism exercises | VCP-1 | Merged (`.gitattributes`, `.dockerignore` open) | #1, #2, #3 |
| v1 | 1 | Foundation: backend, PostgreSQL + Alembic, Next.js shell, Docker, scripts | VCP-2 | Not started | – |
| v1 | 2 | Accounts: sign-up (closes after the first user), sign-in, sessions | VCP-3 | Not started | – |
| v1 | 3 | Vertical slice: `binary-search` end to end, library, editor, sandbox Run/Submit, `exports` rename | VCP-4 | Not started | – |
| v1 | 4 | Sandbox hardening and limits | VCP-5 | Not started | – |
| v1 | 5 | AI tutor (toolbar button; greyed out with a warning popup when `LLM_API_KEY` is unset) | VCP-6 | Not started | – |
| v1 | 6 | Attempt history: Attempts tab and `/submissions/` page | VCP-7 | Not started | – |
| v1 | 7 | E2E verification and README (v1 release) | VCP-10 | Not started | – |
| v2 | 8 | Class-based exercises: script cases, about 37 more Exercism exercises | VCP-8 | Not started | – |
| v3 | 9 | About 60 original pattern exercises in 6 batches (subtasks VCP-12 to VCP-18) | VCP-11 | Not started | – |

VCP-9 (the six seed exercises) was closed without doing: they were dropped as too advanced, and v1 ships with the 51 imported exercises.

## Decisions and local setup

- **Database:** PostgreSQL 17 with SQLAlchemy 2.x and Alembic. Integration tests run against real PostgreSQL through testcontainers; unit and API tests use no database.
- **Frontend:** a Next.js static export served by FastAPI.
- **`.env`:** `LLM_API_KEY` is the OpenAI key copied from `viko-prelegal/.env`. `POSTGRES_PASSWORD` is a fresh random hex value, so it is safe in a URL.
- **Accounts** (2026-12-17): email and password with DB-backed sessions, modelled on `viko-prelegal`'s VIKO-7. The owner is the only user for now, so sign-up closes once the first account exists (`ALLOW_SIGNUP=true` reopens it), only failed sign-ins are rate limited, and password reset is a CLI command. Every run and submit is stored, and the history shows only submits by default.
- **Exercises** (2026-12-17): no LeetCode or NeetCode content, because of copyright and LeetCode's terms. 51 Exercism Python exercises (MIT) are imported by `scripts/import_exercism.py`, which parses the track's tests with `ast` and never runs the clone. Keep `exercises/LICENSE-exercism`. To re-check the reference solutions, run them in a `python:3.14-slim` container with `--network none --read-only` until the sandbox suite exists. The system `python3` is 3.9, so the script keeps `from __future__ import annotations`.
- **Port `127.0.0.1:8002`**, because 8000 is taken by `viko-prelegal` and `pm-app-1`.
- **LLM:** LiteLLM with `model="openai/<LLM_MODEL>"`, `api_base=LLM_BASE_URL` and `api_key=LLM_API_KEY`, so any OpenAI-compatible provider works, OpenRouter included. An empty key disables the tutor only.
- **Sandbox:** the app reaches Docker through a `docker-proxy` compose service and never mounts the socket itself. Expected outputs never enter the sandbox, and comparison happens in the app (PLAN.md §5).

@PLAN.md
