---
paths:
  - "backend/**"
  - "**/compose*.yaml"
---

# Coding practice database

PostgreSQL 17 through SQLAlchemy 2.x (sync engine, psycopg 3) and Alembic. The user-level `~/.claude/rules/database.md` and the `alembic-migrations` skill apply; where they differ, this file wins.

Status: the first migration (`96e804253a75`) creates the schema below, `c947850aa0b6` adds `ck_attempts_hidden_summary`, `f9178de53a91` turns `attempts.sample_results` from `jsonb` into `json`, and `a4d1c07be352` creates `timed_runs`. Every later migration updates this file in the same change.

## Connection and storage

- The backend and Alembic read `DATABASE_URL` (`postgresql+psycopg://user:password@db:5432/practice`), which `compose.yaml` builds from `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` in the root `.env`.
- Credentials live only in the git-ignored `.env`; `.env.example` holds placeholders.
- Data lives in the named Docker volume `practice_pgdata`. Only `docker compose down --volumes` deletes it, and the stop scripts never pass that flag.
- The `app` service waits for the `db` health check (`pg_isready`). `backend/entrypoint.sh` runs `alembic upgrade head`, then starts Uvicorn.

## Sessions

- Routes take a `Session` from the request-scoped `DbSession` dependency (`backend/api/dependencies.py`): commit after the route returns and before the response is sent, rollback if it raises.
- Repositories in `backend/repositories/` take the session as an argument; mapped models live in `backend/repositories/models.py`, with the `Base` naming convention from the `alembic-migrations` skill.

## Schema

Accounts (PLAN.md §10): every user-data row has a `user_id` FK → `users.id` `ON DELETE CASCADE`, and every repository query filters by it, so another user's rows read as missing (404). `exercise_slug` is a folder name under `exercises/`. The API validates it; there is no FK, because the catalog is files. All timestamps are `timestamptz` in UTC.

### users

| Column | Type | Notes |
|---|---|---|
| `id` | `integer` | Primary key `pk_users`, identity |
| `email` | `varchar(320)` | Not null, unique `uq_users_email`. Stored trimmed and lowercase by `services/auth.py`, so uniqueness ignores case |
| `password_hash` | `varchar(255)` | Not null. Argon2 hash (pwdlib) |
| `created_at` | `timestamptz` | Not null, server default `now()` |

### sessions

One row per signed-in browser.

| Column | Type | Notes |
|---|---|---|
| `id` | `integer` | Primary key `pk_sessions`, identity |
| `user_id` | `integer` | Not null, FK `fk_sessions_user_id_users` → `users.id` `ON DELETE CASCADE`, index `ix_sessions_user_id` |
| `token_hash` | `varchar(64)` | Not null, unique `uq_sessions_token_hash`. SHA-256 hex of the `practice_session` cookie; the token itself is never stored |
| `expires_at` | `timestamptz` | Not null. 30 days after sign-in; expired rows are ignored and deleted at the user's next sign-in |
| `created_at` | `timestamptz` | Not null, server default `now()` |

### drafts

The latest editor contents per user and exercise.

| Column | Type | Notes |
|---|---|---|
| `user_id` | `integer` | FK `fk_drafts_user_id_users` → `users.id` `ON DELETE CASCADE` |
| `exercise_slug` | `varchar(100)` | Primary key `pk_drafts` on `(user_id, exercise_slug)` |
| `code` | `text` | Not null. At most 20 KB, enforced by the API |
| `updated_at` | `timestamptz` | Not null, server default `now()`. An autosave sets `now()`; a Run or Submit sets the time its request arrived, and only replaces a draft that is not newer than that |

### attempts

One row per Run or Submit that reached the judge, syntax errors included.

| Column | Type | Notes |
|---|---|---|
| `id` | `integer` | Primary key `pk_attempts`, identity |
| `user_id` | `integer` | Not null, FK `fk_attempts_user_id_users` → `users.id` `ON DELETE CASCADE` |
| `exercise_slug` | `varchar(100)` | Not null |
| `kind` | `varchar(10)` | Not null, CHECK `kind IN ('run', 'submit')` |
| `code` | `text` | Not null. The code that was judged, with NUL stored as U+FFFD |
| `verdict` | `varchar(20)` | Not null, CHECK `verdict IN ('accepted', 'wrong_answer', 'runtime_error', 'timeout', 'memory_exceeded', 'syntax_error', 'runner_error')` |
| `passed_count` | `integer` | Not null, CHECK `passed_count >= 0`. Cases that passed |
| `total_count` | `integer` | Not null, CHECK `passed_count <= total_count`. Cases sent to the runner, including any not run |
| `sample_results` | `json` | Not null. The per-case sample details as shown to the user, object key order included |
| `hidden_summary` | `jsonb` | Null for `run`, set for `submit`: CHECK `(kind = 'submit') = (hidden_summary IS NOT NULL)` (`ck_attempts_hidden_summary`). `{total, passed, failed, errors, timeouts, notRun, firstFailure}` only |
| `duration_ms` | `integer` | Not null |
| `created_at` | `timestamptz` | Not null, server default `now()` |

Indexes:
- `ix_attempts_user_id_exercise_slug_id` on `(user_id, exercise_slug, id)`, for the per-problem history and status;
- `ix_attempts_user_id_id` on `(user_id, id)`, for the cross-problem history paged by `id`.

### tutor_messages

One tutor conversation per user and exercise.

| Column | Type | Notes |
|---|---|---|
| `id` | `integer` | Primary key `pk_tutor_messages`, identity |
| `user_id` | `integer` | Not null, FK `fk_tutor_messages_user_id_users` → `users.id` `ON DELETE CASCADE` |
| `exercise_slug` | `varchar(100)` | Not null |
| `role` | `varchar(10)` | Not null, CHECK `role IN ('user', 'assistant')` |
| `action` | `varchar(20)` | Not null, CHECK `action IN ('hint', 'review', 'mock', 'chat', 'solution')` |
| `content` | `text` | Not null |
| `created_at` | `timestamptz` | Not null, server default `now()` |

Index: `ix_tutor_messages_user_id_exercise_slug_id` on `(user_id, exercise_slug, id)`. Conversations are ordered by `id`, not `created_at`: `now()` is the transaction start, so a question and its reply saved together share a timestamp.

### timed_runs

One row per timed test.

| Column | Type | Notes |
|---|---|---|
| `id` | `integer` | Primary key `pk_timed_runs`, identity |
| `user_id` | `integer` | Not null, FK `fk_timed_runs_user_id_users` → `users.id` `ON DELETE CASCADE` |
| `exercise_slug` | `varchar(100)` | Not null |
| `time_limit_seconds` | `integer` | Not null, CHECK `time_limit_seconds > 0`. At most 4 hours, enforced by the API |
| `started_at` | `timestamptz` | Not null, server default `now()` |
| `finished_at` | `timestamptz` | Null while open. The arrival time of the submit that solved it, or when it was ended, at most the deadline |
| `outcome` | `varchar(20)` | Null while open, CHECK `outcome IN ('solved', 'not_finished')`. CHECK `ck_timed_runs_finished_at`: `(finished_at IS NULL) = (outcome IS NULL)` |

Indexes:
- `ix_timed_runs_user_id_exercise_slug_id` on `(user_id, exercise_slug, id)`, for the best times;
- `uq_timed_runs_user_id_open`, unique on `(user_id)` where `finished_at IS NULL`, so a user has at most one open test.

## Invariants the app relies on

- Every query on `drafts`, `attempts`, `tutor_messages` and `timed_runs` filters by the current user's id.
- Sign-up is allowed only while `users` is empty, unless `ALLOW_SIGNUP=true`. The check and the insert run under `pg_advisory_xact_lock` (raw SQL, because the lock is PostgreSQL-specific), so two first sign-ups can't both succeed.
- No column ever holds hidden-case inputs, expected outputs, actual values or stdout.
- `attempts` is append-only: rows are never updated or deleted.
- A test whose limit has passed may still have a null `finished_at`: reads treat it as over, and starting the next test closes it. Reads never close it, because a submit that arrived in time may still be with the judge.
- The best time per exercise is derived from the `solved` rows, never stored.
- PostgreSQL `text` and `jsonb` reject NUL characters, so `services/text.py` replaces `\0` with U+FFFD in drafts, in attempt code and in every string of `sample_results` before storing. Judging uses the original code.
- Run and Submit save the draft and the attempt in one transaction, opened after the sandbox has finished. The arrival time comes from the database's clock in an earlier short session, so no connection is held during a run.
- An exercise's status is derived per user, never stored. It is `solved` if any `submit` attempt is `accepted`, `attempted` if any attempt exists, and `not_started` otherwise. The library computes it in one grouped query.
- If a slug leaves `exercises/`, its rows are kept and skipped in lists (logged), not deleted.

## Reasons for non-obvious choices

- **Opaque DB-backed sessions, not JWTs:** sign-out really revokes, and the cookie holds nothing readable.
- **Slug, not FK:** exercises are version-controlled files, so the database cannot own their ids.
- **JSON documents for results:** they are only read back whole, in the shape the UI shows, and they follow the judge's output shape. `sample_results` is `json` because `jsonb` re-sorts object keys, which would show the arguments out of signature order.
- **Derived status:** a stored status could disagree with the attempts.
