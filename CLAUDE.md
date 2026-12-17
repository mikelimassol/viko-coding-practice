# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A local-first Python coding interview practice app for the owner's own senior Python interview prep. It follows the LeetCode/NeetCode workflow with an original interface and original exercises. `AGENTS.md` imports this file.

`PLAN.md`, included below, holds the original brief (Part 1), the technical spec (Part 2) and the phased checklist (Part 3). Tick the Part 3 checkboxes as work is done, and keep the spec in sync when a decision changes.

## Development process

Follow the development process and the rules for keeping this file up to date in the user-level `~/.claude/CLAUDE.md`. The Python backend will be `backend/`, and one Jira ticket and PR covers each PLAN.md phase.

**Jira project:** not created yet. Add the key here once it exists.

## Implementation status

No application code yet. Phase 0 is open as PR #1 (branch `phase-0/project-setup`): `.gitignore` (copied from `viko-prelegal`), `.env.example`, `.env`, `.claude/rules/database.md`, `.claude/rules/python-api-conventions.md` and `.claude/skills/openai/SKILL.md` exist. `exercises/` holds 51 MIT-licensed Exercism exercises imported by `scripts/import_exercism.py` (PLAN.md §2.15). The GitHub repository is `mikelimassol/viko-coding-practice`; the Jira project remains. Add the build, lint and test commands here once they exist (the planned ones are in PLAN.md §2.12).

| Phase | Goal | Ticket | Status | PR |
|---|---|---|---|---|
| 0 | Project setup, `.env.example`, `.claude/` rules and skill, 51 Exercism exercises | – | PR open | #1 |
| 1 | Foundation: backend, PostgreSQL + Alembic, Next.js shell, Docker, scripts | – | Not started | – |
| 2 | Accounts: sign-up (closes after the first user), sign-in, sessions | – | Not started | – |
| 3 | Vertical slice: exercise 1, library, editor, sandbox Run/Submit | – | Not started | – |
| 4 | Sandbox hardening and limits | – | Not started | – |
| 5 | AI tutor | – | Not started | – |
| 6 | Attempt history: Attempts tab and `/submissions/` page | – | Not started | – |
| 7 | Class-based exercises: script cases, importing about 35–40 more Exercism exercises | – | Not started | – |
| 8 | Remaining five original exercises | – | Not started | – |
| 9 | E2E verification and README | – | Not started | – |
| 10 | About 60 original pattern exercises in 6 batches, towards about 150 (PLAN.md §2.16) | – | Not started | – |

## Decisions and local setup

- **PostgreSQL 17 instead of the brief's SQLite** (2026-12-17), to match the user-level `database.md` rule, the `alembic-migrations` skill and the sibling `viko-*` projects.
- **Next.js static export served by FastAPI** (2026-12-17), as in `viko-prelegal`.
- **`.env`:** `LLM_API_KEY` is the OpenAI key copied from `viko-prelegal/.env`. `POSTGRES_PASSWORD` is a fresh random hex value, so it is safe in a URL.
- **Accounts** (2026-12-17): email and password with DB-backed sessions, modelled on `viko-prelegal`'s VIKO-7. The owner is the only user for now, so sign-up closes once the first account exists (`ALLOW_SIGNUP=true` reopens it), only failed sign-ins are rate limited, and password reset is a CLI command. Every run and submit is stored, and the history shows only submits by default.
- **Exercises** (2026-12-17): no LeetCode or NeetCode content, because of copyright and LeetCode's terms. 51 Exercism Python exercises (MIT) are imported by `scripts/import_exercism.py`, which parses the track's tests with `ast` and never runs the clone. Keep `exercises/LICENSE-exercism`. To re-check the reference solutions, run them in a `python:3.14-slim` container with `--network none --read-only` until the sandbox suite exists. The system `python3` is 3.9, so the script keeps `from __future__ import annotations`.
- **Port `127.0.0.1:8002`**, because 8000 is taken by `viko-prelegal` and `pm-app-1`.
- **LLM:** LiteLLM with `model="openai/<LLM_MODEL>"`, `api_base=LLM_BASE_URL` and `api_key=LLM_API_KEY`, so any OpenAI-compatible provider works, OpenRouter included. An empty key disables the tutor only.
- **Sandbox:** the app reaches Docker through a `docker-proxy` compose service and never mounts the socket itself. Expected outputs never enter the sandbox, and comparison happens in the app (PLAN.md §2.5).

@PLAN.md
