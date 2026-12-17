# Viko Coding Practice: Implementation Plan

A local-first Python coding interview practice app for the owner's own senior Python interview prep. It follows the LeetCode/NeetCode workflow with an original interface and original exercises.

- Part 1 is the original brief, kept word for word as the source of the requirements.
- Part 2 is the technical spec, which follows the conventions of the sibling `viko-prelegal` and `viko-trading` projects and the user-level `~/.claude` rules.
- Part 3 is the phased implementation checklist: tick each box as the work is done.

---

## Part 1: Original brief

> Build a working local-first Python coding interview practice app. This is for my own senior Python interview prep. Take inspiration from the workflow of LeetCode and NeetCode, with an original interface and original exercises.
>
> I want to open a problem, write Python in the browser, run sample tests, submit against hidden tests, and ask an AI tutor for help without seeing the answer immediately.
>
> Use FastAPI for the backend and SQLite for local progress and submissions. Keep the frontend simple. I want a readable, usable first version that I can run locally and extend later.
>
> Build one complete workflow first, then add the remaining exercises.
>
> 1. Problem library
>    - Filter by difficulty and topic.
>    - Show the prompt, examples, constraints, and Python starter code.
>    - Seed six original exercises covering dictionaries, grouping, sorting and intervals, sliding windows, queues, and a practical transaction-processing problem.
>    - Keep exercises and tests in version-controlled files so I can add more without changing application code.
>
> 2. Editor and test runner
>    - Put the prompt next to a Python editor.
>    - Run checks sample cases. Submit checks samples and hidden cases.
>    - Show pass/fail, syntax errors, exceptions, and timeouts. For hidden cases, show a summary without exposing inputs or expected outputs.
>    - Save attempts and the latest draft for each exercise.
>    - Execute submitted code in a separate, restricted Docker container. Disable networking, run as a non-root user, limit CPU, memory, processes, time, and output, and keep app credentials, hidden tests, and the Docker socket out of the container. Run the test comparison outside the submitted-code process.
>    - If the isolated runner is unavailable, disable Run and Submit and show a clear setup message.
>
> 3. AI tutor
>    - Add three actions: "Give me a hint", "Review my attempt", and "Mock interview". Include a chat box for follow-up questions.
>    - Give one small hint at a time. Review my reasoning, edge cases, readability, and time and space complexity. In mock interview mode, ask one question at a time and let me answer before giving feedback.
>    - Reveal a full solution only when I explicitly ask for it.
>    - Send only the problem statement, my current code, and relevant sample-test feedback. Keep hidden tests out of AI requests.
>    - Use a configurable OpenAI-compatible provider through server-side environment variables for the base URL, model, and API key, so I can use OpenRouter if I choose. Include a .env.example with placeholders. Keep the app usable without an API key.
>
> Before coding, inspect the repository and give a brief implementation outline, then proceed. Verify the app end to end with a passing attempt, a failing attempt, a timeout, and the AI tutor disabled. Document how to start it locally and add an exercise.

---

## Part 2: Technical spec

### 2.1 Decisions that differ from the brief

| Brief | Spec | Why |
|---|---|---|
| SQLite | **PostgreSQL 17** through SQLAlchemy 2.x (sync, psycopg 3) and Alembic, in Docker Compose with a named volume | Decided 2026-12-17 to match the user-level `database.md` rule, the `alembic-migrations` skill and the sibling projects. `viko-trading` made the same switch. Still local-first: everything runs on `127.0.0.1`. |
| "Keep the frontend simple" | **Next.js static export** served by FastAPI, as in `viko-prelegal` | Decided 2026-12-17. One origin and one port, with vitest component tests. "Simple" means few pages and no client state library. |
| (not in the brief) | **Accounts** (email and password sign-up and sign-in) and an **attempt history** (per problem and across all problems) | Added 2026-12-17. The owner is the only user for now, so sign-up closes once the first account exists (§2.13), and limits stay light. |

### 2.2 Stack

| Layer | Choice |
|---|---|
| Backend | `backend/`: a uv project with Python 3.14 and FastAPI, served by Uvicorn through an app factory (`main:create_app --factory`) |
| Database | PostgreSQL 17 (`postgres:17-alpine`), SQLAlchemy 2.x mapped models, Alembic migrations in `backend/migrations/` |
| LLM | LiteLLM `completion()` against any OpenAI-compatible endpoint (`model="openai/<LLM_MODEL>"`, `api_base=LLM_BASE_URL`, `api_key=LLM_API_KEY`) |
| Sandbox | A separate `runner/` image (Python 3.14 slim plus a small harness), started per Run or Submit through the Docker Engine API (`docker` Python SDK) behind a socket proxy |
| Frontend | `frontend/`: Next.js static export, CodeMirror 6 (`@uiw/react-codemirror` + `@codemirror/lang-python`), `react-markdown` for prompts, vitest |
| Packaging | One multi-stage `Dockerfile` (frontend build, then a uv runtime image), plus `compose.yaml` with the `db`, `docker-proxy` and `app` services |
| Port | `127.0.0.1:8002`, because 8000 is used by `viko-prelegal` and `pm-app-1` on this machine |

Before using any library API, check its current docs with context7 (user rule). Before touching frontend code, read `frontend/node_modules/next/dist/docs/`, because the installed Next.js version has breaking changes.

### 2.3 Repository layout (target)

```
.
├── .claude/
│   ├── rules/database.md                 # schema source of truth (§2.6)
│   ├── rules/python-api-conventions.md   # backend-specific rules (§2.10)
│   └── skills/openai/SKILL.md            # adapted LLM skill (§2.8)
├── .env.example
├── compose.yaml
├── Dockerfile                            # app image: frontend build + backend runtime
├── exercises/<slug>/...                  # exercise data (§2.4)
├── runner/
│   ├── Dockerfile                        # sandbox image
│   └── harness.py                        # runs user code, prints JSON results
├── backend/
│   ├── main.py  cli.py  exceptions.py  alembic.ini  entrypoint.sh  pyproject.toml
│   ├── api/         # health, auth, exercises, attempts, runner, tutor; schemas.py; dependencies.py
│   ├── services/    # auth, rate_limit, catalog, judge (compare), sandbox, attempts, progress, tutor; models.py
│   ├── repositories/  # models.py, database.py, user, session, draft, attempt, tutor_message
│   ├── migrations/
│   └── tests/{unit,api,integration,sandbox}/  helpers.py
├── frontend/
├── e2e/                                  # Playwright end-to-end tests
└── scripts/  start-{mac,linux}.sh  stop-{mac,linux}.sh  start-windows.ps1  stop-windows.ps1
```

### 2.4 Exercise format (data, not code)

Each exercise is a folder under `exercises/`. Adding a folder adds an exercise without any application code change. The backend loads and validates every folder at startup with Pydantic (`extra="forbid"`) and refuses to start if one is invalid, naming the file and field.

```
exercises/merge-inventory-counts/
├── exercise.json     # metadata (below)
├── prompt.md         # problem statement, Markdown
├── starter.py        # starter code shown in the editor
├── solution.py       # reference solution: used by tests and "Show solution", never sent to the AI
├── samples.json      # visible cases: shown in the UI, used by Run and Submit
└── hidden.json       # hidden cases: used only by Submit, never sent to the browser, the AI or the sandbox as data files
```

`exercise.json` (camelCase, read through `CamelModel`):

```json
{
  "slug": "merge-inventory-counts",
  "title": "Merge Inventory Counts",
  "difficulty": "easy",
  "topics": ["dictionaries"],
  "entrypoint": "merge_counts",
  "exports": ["merge_counts"],
  "constraints": ["1 <= len(warehouses) <= 50", "Counts are integers in [0, 10^6]"],
  "examples": [
    {"input": "warehouses = [[\"a\", 2], [\"b\", 1]], ...", "output": "[\"b\"]", "explanation": "..."}
  ],
  "compare": "exact",
  "timeLimitMs": 2000,
  "order": 1,
  "source": null
}
```

- `difficulty` is one of `easy`, `medium`, `hard`.
- `topics` comes from a fixed list in `services/models.py`: `dictionaries`, `grouping`, `sorting`, `intervals`, `sliding-window`, `queues`, `simulation`, `strings`, `math`, `stack`, `recursion`, `binary-search`, `dynamic-programming`, `backtracking`, `greedy`, `matrix`, `bit-manipulation`, `parsing`, `trees`, `graphs`, `two-pointers`, `prefix-sums`, `linked-lists`, `heaps`, `tries`, `union-find`, `topological-sort`, `shortest-paths`, `design`. Adding a topic is the one change that touches code, and it is a one-line edit.
- `slug` must equal the folder name.
- `exports` lists every top-level name the cases use: functions, classes and constants. `entrypoint` is the default function, shown first in the UI. The Phase 0 import wrote this field as `functions`, and Phase 7 renames it.
- `examples[].explanation` may be `null`, and `constraints` may be empty.
- `pattern` (optional until Phase 10, then required) is one of the 18 interview pattern categories in §2.16. The library can group by it, and a coverage test checks the per-pattern targets.
- `support` (optional) lists shared helper modules from `exercises/_support/` (§2.16), for example `["linked_list"]`.
- Folders whose names start with `_` or `.` are not exercises. The catalog skips them, and the app never serves or sends them anywhere.
- `source` is `null` for original exercises. Imported ones record where they came from: `{name, url, license, originalSource, originalSourceUrl}`. The UI shows it as an attribution line under the prompt.
- A case in `samples.json` or `hidden.json` is one JSON object per line:
  - `{"args": {"param": value, ...}, "expected": value}` for a return value;
  - `{"args": {...}, "error": {"type": "ValueError", "message": "..." | null}}` for an expected exception. The exception's class name must match, and its `args[0]` too unless `message` is `null`.
  - Optional `"function": "decode"` calls another exported function instead of `entrypoint`.
  - `{"script": [step, ...]}` is a **script case** for class-based exercises (Phase 7), described below.
  - Optional `"compare": "unordered"` overrides the exercise's `compare` for that case.
  - `args` lists the parameters in signature order, and the harness passes them **positionally**, so a user who renames a parameter still passes. Values are plain JSON.
- `compare` is `exact` (deep equality after JSON round-tripping, so a tuple equals a list) or `unordered` (the top-level list is compared as a multiset, which suits answers in "any order"). Further modes are added only when an exercise needs one.
- Validation also checks that:
  - `starter.py` and `solution.py` parse, and every name in `exports` is defined at the top level of both;
  - every case's `function`, and every name a script step starts from, is in `exports` (or bound by an earlier `let`);
  - there are at least 2 samples, all of them value cases (not exception cases), and at least 3 hidden cases;
  - slugs are unique.

**Script cases (class-based exercises).** A script runs its steps in order, in one fresh namespace per case. Each step is a JSON object:

| Field | Meaning |
|---|---|
| `call` | A dotted path that starts from an exported name or a variable from an earlier `let`. Examples: `"LinkedList"` (construct), `"lst.push"` (method), `"Zipper.from_tree"` (classmethod), `"puzzle"` (just the variable, for `view`). |
| `args` | Positional arguments as a JSON list. Omit `call`'s parentheses entirely with `"args": null` to read an attribute or variable without calling it. |
| `then` | Optional chained calls on the result, `[{"call": "left", "args": []}, {"call": "value", "args": []}]`, for `zipper.left().value()`. |
| `let` | Optional variable name that binds the result for later steps. |
| `view` | Optional transform applied *inside the sandbox* before the result is returned: `"repr"`, `"str"`, `"len"`, `"bool"`, `"list"` (iterate), `{"contains": value}` (`value in result`) or `{"equals": value}` (`result == value`, using the user's `__eq__`). |
| `expected` | Optional expected (serialised) value, compared **outside** the sandbox like a value case. |
| `error` | Optional `{"type", "message"}`: the step must raise this. |

Steps with neither `expected` nor `error` must simply not raise. A value anywhere in `args`, `then` or `view` may be `{"$ref": "NAME"}`, which resolves to an exported name or a `let` variable. This covers constants such as `SUBLIST` and `YACHT`, and passing one object to another.

Results are serialised by the harness:
- JSON types stay as they are, and tuples become lists;
- sets become sorted lists;
- instances of classes defined in the user's code become `{"__class__": "TreeNode", <public attributes>...}`, so `TreeNode` and `Point` results compare structurally;
- anything else (functions, generators, other objects) becomes `{"__repr__": "..."}`.

Example (linked-list):

```json
{"script": [
  {"let": "lst", "call": "LinkedList", "args": []},
  {"call": "lst.push", "args": [11]},
  {"call": "lst.push", "args": [13]},
  {"call": "lst.pop", "args": [], "expected": 13},
  {"call": "lst.pop", "args": [], "expected": 11},
  {"call": "lst.pop", "args": [], "error": {"type": "IndexError", "message": "List is empty"}}
]}
```

The UI and the tutor render a script as Python (`lst = LinkedList()`, `lst.push(11)`, `lst.pop()  # expected 13`), and a failing sample shows the first step that failed.

**Imported exercises (Exercism, MIT):** 51 exercises imported on 2026-12-17. See §2.15 for how they were chosen and checked.

**Seed exercises** (original wording and data; none copies a known problem statement):

| # | Slug | Difficulty | Topics | Gist |
|---|---|---|---|---|
| 1 | `merge-inventory-counts` | easy | dictionaries | Combine `(sku, qty)` counts from several warehouses. Return the SKUs whose total is below a reorder threshold, sorted by total and then by SKU. **The vertical-slice exercise.** |
| 2 | `group-customer-emails` | medium | grouping, dictionaries | Normalise email addresses (case, dots and `+tag` in the local part for listed providers only) and group customer ids that share one inbox. Return the groups with more than one id. |
| 3 | `common-free-windows` | medium | sorting, intervals | Given each attendee's busy intervals and a working day, return the free windows of at least `duration` minutes shared by everyone. |
| 4 | `peak-request-window` | medium | sliding-window | Given sorted request timestamps and a window `w` seconds long, return the maximum number of requests in any window and the earliest start that reaches it. |
| 5 | `round-robin-jobs` | medium | queues, simulation | Simulate a CPU scheduler with a time quantum, where jobs arrive over time. Return the completion order and each job's finish time. Uses `collections.deque`. |
| 6 | `settle-transactions` | hard | simulation, dictionaries, sorting | A ledger: apply deposits, withdrawals and transfers in timestamp order, ignore duplicate transaction ids, reject anything that would overdraw an account, and return the final balances and the rejected ids with reasons. |

### 2.5 Sandbox runner (security-critical)

**Flow for Run and Submit:**

1. The app enforces a 20 KB size limit on the code, then calls `ast.parse` on it in the app process. Parsing executes nothing. A `SyntaxError` returns the `syntax_error` verdict with its line and column, and no container starts.
2. The app builds one JSON payload: `{code, timeLimitMs, cases: [...]}`. A value or exception case is sent as `{index, function, args}`, with `args` as a list in signature order. A script case is sent as `{index, script}`, with each step's `expected` and `error` removed. Run sends only the sample cases; Submit sends the samples and then the hidden cases. **Expected outputs never enter the payload**, so the sandbox cannot see them.
3. The app creates a fresh container from `coding-practice-runner:latest` with the hardened settings below, writes the payload to its stdin, then waits for it to exit under a wall-clock limit.
4. The harness writes one JSON result per case to a dedicated result channel (a pipe on fd 3, kept separate from user `print` output): `{index, status: "ok" | "error" | "timeout", value, stdout, error: {type, message, line, traceback}, durationMs}`. Here `error.message` is `str(args[0])` when the exception has args. A script case returns `steps: [{status, value, error}]` instead of a single `value`. The harness stops at the first step that raises; because it doesn't know the expectations, the app judges whether that raise was expected. The per-case time limit covers the whole script.
5. **Outside the sandbox**, the app parses the results and discards anything malformed or over the size limit (treated as a runner error). For a value case it compares `value` with `expected` using the case's or the exercise's `compare` mode. For an exception case, the case passes only when `status` is `error` and the type (and message, if given) match. A value case that raises is a `runtime_error`, and an exception case that returns is a wrong answer. A script case passes when every step with an `expected` or `error` matches and no other step raised. Its result names the first failing step.
6. The container is always removed, in a `finally` block, including after a timeout or when the app fails to parse the output.

**Container settings** (set by the app in one place, `services/sandbox.py`, and covered by tests):

| Limit | Setting |
|---|---|
| Network | `network_mode="none"` |
| User | non-root `uid 10001` set in the image, and `user="10001:10001"` on create |
| Privileges | `cap_drop=["ALL"]`, `security_opt=["no-new-privileges"]`, `privileged=False` |
| Filesystem | `read_only=True`; `tmpfs={"/tmp": "size=16m,noexec,nosuid"}`; no volumes or bind mounts |
| Memory | `mem_limit="256m"`, `memswap_limit="256m"` (no swap). An OOM kill gives the `memory_exceeded` verdict |
| CPU | `nano_cpus=1_000_000_000` (1 CPU) |
| Processes | `pids_limit=64` |
| Files | ulimits `nofile=64`, `fsize=1 MB` |
| Time | Per case: `timeLimitMs`, enforced by the harness with `signal.setitimer`. Whole container: the sum of the case limits plus 3 s, capped at 30 s and enforced by the app, which kills the container. Cases with no result then count as `timeout`. |
| Output | User `stdout`/`stderr` is captured at 4 KB per case. The app reads at most 512 KB from the result channel and logs and ignores the rest. |
| Environment | Empty: no `environment=` is passed, so no app variables or credentials reach the container |
| Docker socket | Never mounted into the sandbox |
| Exercises | Never mounted. The image holds only `harness.py`. |
| Concurrency | At most 2 sandboxes at once (an `asyncio.Semaphore`). Further requests queue, and the queue wait counts toward the request's timeout. |

**How the app reaches Docker:** the `app` container does not mount `/var/run/docker.sock`. Compose runs a `docker-proxy` service (for example `tecnativa/docker-socket-proxy`) that mounts the socket read-only and exposes only the container endpoints and image inspection on an internal compose network with no published port. The app connects with `DOCKER_HOST=tcp://docker-proxy:2375`. Check the proxy's current environment flags against its docs when implementing.

**Remaining risk (accepted for a local, single-user app):** anything that can reach the proxy can create a container with arbitrary settings. The proxy is unreachable from the host network, and only the app can reach it.

**Runner image:** built by the start scripts (`docker build --tag coding-practice-runner:latest runner/`) before `docker compose up`, because compose `--wait` does not suit a build-only service. The sandbox containers run on the host Docker daemon, so the app never runs Docker inside Docker.

**Availability:** `GET /api/runner/status` pings Docker through the proxy and inspects the runner image, and returns `{available, reason}`. The check runs at startup and is cached for 10 s. When the runner is unavailable, the UI disables Run and Submit and shows: *"Code runner unavailable: \<reason\>. Start Docker and run scripts/start-mac.sh (it builds the runner image)."* Run and Submit also return 503 in that state.

**Verdicts** (overall attempt): `accepted`, `wrong_answer`, `runtime_error`, `timeout`, `memory_exceeded`, `syntax_error`, `runner_error`. A wrong answer takes precedence over a timeout on later cases, so the first failing case decides the verdict.

**What the browser sees:**
- Samples: each case's args, expected value, actual value, status, captured stdout, and error type, message and line.
- Hidden cases: only `{total, passed, failed, errors, timeouts}`, plus the ordinal of the first failing hidden case (for example "hidden case 4 of 12 failed: wrong answer"). Never their inputs, expected outputs, actual values or stdout. The API schema has no field that could carry them, and an API test enforces this.

### 2.6 Database

PostgreSQL 17 via SQLAlchemy 2.x (sync engine, psycopg 3) and Alembic. The user-level `database.md` rule and `alembic-migrations` skill apply. Phase 0 copies this section into `.claude/rules/database.md`, which then becomes the source of truth and is updated in the same change as each migration.

**Connection and storage:**
- Alembic and the app read `DATABASE_URL` (`postgresql+psycopg://user:password@db:5432/practice`), which `compose.yaml` builds from the `POSTGRES_*` values in `.env`.
- The data lives in the named volume `practice_pgdata`. Only `docker compose down --volumes` deletes it, and the stop scripts never pass that flag.
- `app` waits for the `db` health check (`pg_isready`). `backend/entrypoint.sh` runs `alembic upgrade head` and then `exec uvicorn`.
- Routes get a `Session` from the request-scoped `DbSession` dependency, which commits after the route and rolls back if it raises. Repositories take the session as an argument.
- `Base` uses the naming convention from the `alembic-migrations` skill.

**Accounts:** every row of user data belongs to a user, and each repository query filters by `user_id`, so another user's rows read as missing (404). Sign-up and sessions are described in §2.13.

**Schema:**

#### users

| Column | Type | Notes |
|---|---|---|
| `id` | `integer` | Primary key `pk_users`, identity |
| `email` | `varchar(320)` | Not null, unique `uq_users_email`. Stored trimmed and lowercase, so uniqueness ignores case. |
| `password_hash` | `varchar(255)` | Not null. Argon2 hash (pwdlib). |
| `created_at` | `timestamptz` | Not null, server default `now()` |

#### sessions
One row per signed-in browser.

| Column | Type | Notes |
|---|---|---|
| `id` | `integer` | Primary key `pk_sessions`, identity |
| `user_id` | `integer` | Not null, FK → `users.id` `ON DELETE CASCADE`, index `ix_sessions_user_id` |
| `token_hash` | `varchar(64)` | Not null, unique `uq_sessions_token_hash`. The SHA-256 hex of the session cookie; the token itself is never stored. |
| `expires_at` | `timestamptz` | Not null. Set to 30 days after sign-in. Expired rows are ignored and deleted at the user's next sign-in. |
| `created_at` | `timestamptz` | Not null, server default `now()` |

#### drafts
The latest editor contents per user and exercise.

| Column | Type | Notes |
|---|---|---|
| `user_id` | `integer` | FK → `users.id` `ON DELETE CASCADE`. Part of the primary key. |
| `exercise_slug` | `varchar(100)` | A slug from `exercises/`, validated by the API. There is no FK, because the catalog is files. Primary key `pk_drafts` on `(user_id, exercise_slug)`. |
| `code` | `text` | Not null. At most 20 KB, enforced by the API. |
| `updated_at` | `timestamptz` | Not null, server default `now()`, `onupdate` |

#### attempts
One row per Run or Submit that reached the judge, syntax errors included.

| Column | Type | Notes |
|---|---|---|
| `id` | `integer` | Primary key `pk_attempts`, identity |
| `user_id` | `integer` | Not null, FK → `users.id` `ON DELETE CASCADE` |
| `exercise_slug` | `varchar(100)` | Not null |
| `kind` | `varchar(10)` | Not null, CHECK `kind IN ('run', 'submit')` |
| `code` | `text` | Not null. The exact code that was judged. |
| `verdict` | `varchar(20)` | Not null, CHECK in the verdict list (§2.5) |
| `passed_count`, `total_count` | `integer` | Not null, CHECK `0 <= passed_count <= total_count` |
| `sample_results` | `jsonb` | Not null. The per-case sample details exactly as shown to the user. |
| `hidden_summary` | `jsonb` | Null for `run`. The summary counts only, never case data. |
| `duration_ms` | `integer` | Not null |
| `created_at` | `timestamptz` | Not null, server default `now()` |

Indexes:
- `ix_attempts_user_id_exercise_slug_id` on `(user_id, exercise_slug, id)`, for the per-problem history and status;
- `ix_attempts_user_id_id` on `(user_id, id)`, for the cross-problem history paged by `id`.

#### tutor_messages
One tutor conversation per user and exercise.

| Column | Type | Notes |
|---|---|---|
| `id` | `integer` | Primary key, identity |
| `user_id` | `integer` | Not null, FK → `users.id` `ON DELETE CASCADE` |
| `exercise_slug` | `varchar(100)` | Not null |
| `role` | `varchar(10)` | Not null, CHECK `role IN ('user', 'assistant')` |
| `action` | `varchar(20)` | Not null, CHECK `action IN ('hint', 'review', 'mock', 'chat', 'solution')` |
| `content` | `text` | Not null |
| `created_at` | `timestamptz` | Not null, server default `now()` |

Index: `(user_id, exercise_slug, created_at)`.

**Invariants:**
- Every query on `drafts`, `attempts` and `tutor_messages` filters by the current user's `id`.
- An exercise's status is derived per user, not stored. It is `solved` if any `submit` attempt is `accepted`, `attempted` if any attempt exists, and `not_started` otherwise. The library computes it in one grouped query.
- `attempts` is append-only.
- Run and Submit save the draft in the same transaction as the attempt.
- No column ever holds hidden-case inputs, expected outputs or actual values.
- If a slug disappears from `exercises/`, its rows are kept and skipped in lists (logged), not deleted.

**Reasons:** sessions are opaque tokens stored in the database rather than JWTs, so sign-out really revokes them. Using a slug instead of an FK means exercises stay files that git versions. `jsonb` holds the results because they are only ever read back whole, in the shape the UI shows. Status is derived so that it can never disagree with the attempts.

### 2.7 API

All JSON is camelCase through `CamelModel` (user rule). An API test asserts that every OpenAPI property is camelCase. Unknown `/api/*` paths return a JSON 404, and everything else serves the static frontend.

| Method and path | Purpose |
|---|---|
| `GET /api/health` | Liveness, including a database ping |
| `GET /api/exercises?difficulty=&topic=` | Library list: slug, title, difficulty, topics, status, order |
| `GET /api/exercises/{slug}` | Prompt, examples, constraints, starter, sample cases, the draft (or `null`) and the status |
| `PUT /api/exercises/{slug}/draft` | `{code}`, called by autosave |
| `POST /api/exercises/{slug}/run` | `{code}`: judges the sample cases, saves the draft and an attempt, returns the result |
| `POST /api/exercises/{slug}/submit` | `{code}`: judges samples and hidden cases, saves the draft and an attempt, returns the result with the hidden summary |
| `GET /api/attempts?slug=&verdict=&kind=&before=&limit=` | Attempt history, newest first, without the code (§2.14) |
| `GET /api/attempts/{id}` | One attempt: its code, sample results and hidden summary |
| `GET /api/progress?tz=` | Solved counts by difficulty, total submits and the current streak |
| `GET /api/exercises/{slug}/solution` | The reference `solution.py`. The UI only calls it after a confirm dialog. |
| `GET /api/runner/status` | `{available, reason}` |
| `GET /api/tutor/status` | `{enabled, model}`. `enabled` is false when `LLM_API_KEY` is empty. |
| `GET /api/exercises/{slug}/tutor/messages` | The conversation |
| `POST /api/exercises/{slug}/tutor` | `{action, code, message?}`: returns the assistant message and stores both turns |
| `DELETE /api/exercises/{slug}/tutor/messages` | Starts a new conversation |

Accounts (§2.13): `GET /api/auth/status` (`{signupOpen}`), `POST /api/auth/sign-up`, `POST /api/auth/sign-in`, `POST /api/auth/sign-out` and `GET /api/auth/me`. Every route except `/api/health` and `/api/auth/*` takes `CurrentUser` and returns 401 without a valid session.

Errors: an unknown slug, or another user's attempt, gives 404. A runner that is unavailable, or a tutor that isn't configured, gives 503 with a clear `detail`. An LLM failure gives 502. Code over 20 KB or a message over 4000 characters gives 422.

### 2.8 AI tutor

**Configuration** (server-side only, in `.env`):

| Variable | Example | Notes |
|---|---|---|
| `LLM_BASE_URL` | `https://api.openai.com/v1` or `https://openrouter.ai/api/v1` | Must include `/v1` |
| `LLM_MODEL` | `gpt-6-luna` (OpenAI) or `openai/gpt-6-luna` (OpenRouter) | The code adds the `openai/` LiteLLM routing prefix, so it is not part of this value |
| `LLM_API_KEY` | (empty) | Empty means the tutor is disabled and everything else still works |

The call is `litellm.completion(model=f"openai/{LLM_MODEL}", api_base=LLM_BASE_URL, api_key=LLM_API_KEY, messages=..., reasoning_effort="low")`. It goes through the single boundary function `services.tutor._complete`, which every test stubs. No test calls a real provider.

**Context sent to the model.** `services/tutor.py` builds it, and it is the only module that builds LLM messages. It contains only:
1. the system prompt for the action;
2. the problem statement: title, `prompt.md`, examples, constraints and the entrypoint signature;
3. the user's current code from the request;
4. the latest `run` attempt's sample results for this exercise, if any (sample args, expected and actual values, errors);
5. the stored conversation for this exercise (the last 30 messages) and the new user message.

Hidden cases, the hidden summary, `solution.py` and other exercises are never included. A unit test builds the messages for an exercise whose hidden cases contain sentinel strings, and asserts that none of the sentinels appears in the result.

**Actions:**

| Action | Behaviour |
|---|---|
| `hint` | Gives one small next-step hint of at most 3 sentences. It doesn't give code or name the full algorithm. Each further hint builds on the earlier ones in the conversation. |
| `review` | Reviews the user's reasoning, correctness against edge cases (listing ones the sample results don't cover), readability and idiomatic Python, and the time and space complexity with Big-O, plus one concrete improvement. It doesn't rewrite the solution. |
| `mock` | Starts an interviewer persona that asks one question at a time (clarifications, approach, complexity, edge cases, follow-ups) and waits for the answer before giving feedback. It stays in this mode for `chat` turns until the conversation is cleared. |
| `chat` | A follow-up question, answered under the same no-spoilers rules. |
| `solution` | Sent only by the "Show full solution" button after a confirm dialog. It is the only action whose system prompt allows a complete solution. |

Every non-`solution` system prompt forbids complete solutions and full working code. If the user asks for the answer in chat, the tutor points them to the "Show full solution" button, so the reveal is a deliberate click and not a judgment call by the model.

**Without a key:** the tutor panel shows "AI tutor is off. Set LLM_API_KEY in .env and restart to enable it." and its buttons are disabled. The library, editor, Run and Submit all work as normal.

**Project skill:** Phase 0 copies `.claude/skills/openai/SKILL.md` from `viko-prelegal` and adapts it. Instead of OpenAI with `OPENAI_API_KEY`, it uses an OpenAI-compatible base URL, model and key from `LLM_*`. It keeps the Structured Outputs snippet for later use. The tutor returns plain text, so it does not need structured output.

### 2.9 Frontend

Static export served by FastAPI at `/`. Static export has no dynamic routes, so pages take query parameters, as `viko-prelegal` does.

- **`/`, Problem library:** a difficulty filter (All, Easy, Medium, Hard), topic chips, and a table with the status icon, title, difficulty and topics. Filters are kept in the URL query.
- **`/problem/?slug=…`, Workspace:** a two-pane layout.
  - Left pane tabs: **Description** (the Markdown prompt, examples, constraints), **Attempts** (this problem's history, §2.14) and **Tutor** (the three action buttons, "Show full solution", the conversation and a chat box).
  - Right pane: the CodeMirror Python editor (4-space indent and Tab behaviour) with **Reset to starter**, **Run** and **Submit**, and below it a results panel.
  - The results panel shows the verdict banner, the sample cases (expandable, each with args, expected, actual, stdout and error) and the hidden summary line.
  - Autosave: 800 ms after the last edit, one save at a time with the newest winning, flushed on page hide. The editor shows Saved, Saving… or Not saved.
  - When the runner is unavailable, Run and Submit are disabled and the setup message (§2.5) is shown above the editor. When the tutor is disabled, the tutor tab shows its notice.
  - Keyboard: `Ctrl/Cmd+Enter` runs and `Ctrl/Cmd+Shift+Enter` submits.
- **`/login/` and `/signup/`:** a single form each. `/signup/` shows "Sign-up is closed" when `signupOpen` is false. `/` redirects to `/login/` without a session.
- **Header:** the app name, links to Problems and Submissions, the user's email and Sign out.
- **`/submissions/`:** the cross-problem history (§2.14).
- `lib/api.ts` is a typed fetch wrapper that sends the cookie and turns any 401 into a redirect to `/login/`. With no state library, each page uses `useState` and `useEffect` plus a small `useApi` hook.
- Visual design is original: no LeetCode or NeetCode colours, logos or layouts copied beyond the generic prompt-beside-editor pattern.

### 2.10 Environment and Claude project configuration

**`.env.example`** (copied to the git-ignored `.env`):

```dotenv
# Copy to .env and fill in. Compose reads it automatically.

# AI tutor (optional). Any OpenAI-compatible API; leave LLM_API_KEY empty to run without the tutor.
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-6-luna
LLM_API_KEY=
# OpenRouter instead:
# LLM_BASE_URL=https://openrouter.ai/api/v1
# LLM_MODEL=openai/gpt-6-luna

# PostgreSQL creates this user and database on first start (empty volume only).
# The password is placed in a URL, so avoid @ : / % # ? or URL-encode them.
POSTGRES_USER=practice
POSTGRES_PASSWORD=change-me
POSTGRES_DB=practice

# Sign-up is open only until the first account exists. Set to true to allow more accounts.
# ALLOW_SIGNUP=false

# Only for `npm run dev`: lets the frontend dev server on :3000 call the API.
# CORS_ORIGINS=http://localhost:3000
```

`compose.yaml` builds `DATABASE_URL` and `DOCKER_HOST` itself. Neither belongs in `.env`.

**`.claude/` (copied from the sibling projects and adapted):**

| File | Source | Content |
|---|---|---|
| `.claude/rules/database.md` | Structure of `viko-prelegal/.claude/rules/database.md` | Path-scoped to `backend/**` and `compose*.yaml`. Covers where things are, connection and storage, the schema from §2.6, invariants and reasons. |
| `.claude/rules/python-api-conventions.md` | Structure of `viko-prelegal/.claude/rules/python-api-conventions.md` (the user-level `python-conventions.md` requires it) | Path-scoped to `backend/**`. Records that `backend/` is a uv project on Python 3.14, that common exceptions live in `backend/exceptions.py` and service models in `services/models.py`, and that `CamelModel` is the shared base. Exercises are loaded by `services/catalog.py` from `/app/exercises` in Docker. LLM calls are stubbed at `services.tutor._complete` and Docker at `services.sandbox` (the client factory). Routes live one module per feature under `api/`. Points to `database.md`. |
| `.claude/skills/openai/SKILL.md` | `viko-prelegal/.claude/skills/openai/SKILL.md` | LiteLLM with an OpenAI-compatible provider from the `LLM_*` variables (§2.8) |

User-level guides that already apply and are not copied: `~/.claude/rules/python-conventions.md`, `~/.claude/rules/database.md`, `~/.claude/skills/alembic-migrations`, the `python-developer` and `python-reviewer` agents, and the development process in `~/.claude/CLAUDE.md`.

### 2.11 Docker and scripts

- **`Dockerfile`** (build context is the repo root), following `viko-prelegal`:
  - A `node` stage runs `npm ci && npm run build` to produce `frontend/out`.
  - A `ghcr.io/astral-sh/uv:*-python3.14-*-slim` stage runs `uv sync --locked --no-dev`, then copies `backend/`, `exercises/` (to `/app/exercises`) and `frontend/out`.
  - The runtime runs as the non-root `app` user, with a `HEALTHCHECK` on `/api/health` and `ENTRYPOINT ["./entrypoint.sh"]`.
- **`runner/Dockerfile`:** `python:3.14-slim`, a `runner` user with `uid 10001`, only `harness.py`, `USER 10001`, and `ENTRYPOINT ["python", "-I", "-S", "/opt/harness/harness.py"]`. There is no pip and no extra packages; the standard library only.
- **`compose.yaml`:**
  - `db`: Postgres 17 with a health check and the `practice_pgdata` volume.
  - `docker-proxy`: the Docker socket mounted read-only, an internal network and no published ports.
  - `app`: builds `.`, depends on a healthy `db`, receives `DATABASE_URL`, `DOCKER_HOST`, `LLM_*` and `CORS_ORIGINS`, is published on `127.0.0.1:8002:8000`, and sits on the default and internal networks.
- **Scripts:** these follow the user-level Docker convention.
  - `start-mac.sh` and `start-linux.sh` (POSIX `sh`, `set -eu`) and `start-windows.ps1` (`$ErrorActionPreference = 'Stop'`, passing on `$LASTEXITCODE`) resolve the repo root, fail with a hint if `.env` is missing, build the runner image, run `docker compose --project-directory "$repo_root" up --build --detach --wait`, and print `http://localhost:8002`.
  - The stop scripts run `docker compose down` and never pass `--volumes`.

### 2.12 Testing

Backend, run from `backend/`:

```bash
uv run --locked ruff check . && uv run --locked ruff format --check .
uv run --locked mypy
uv run --locked pytest -m "not integration and not sandbox"   # no Docker needed
uv run --locked pytest -m integration                          # PostgreSQL via testcontainers
uv run --locked pytest -m sandbox                              # needs Docker + the runner image
uv run --locked pytest tests/unit/test_judge.py::test_unordered_compare   # a single test
```

| Suite | Covers |
|---|---|
| `tests/unit/` | Catalog validation (bad folder → clear error), judge comparison modes, verdict precedence, hidden-summary shaping, tutor message building (the sentinel leak test), syntax pre-check, sandbox container settings (asserted on the kwargs passed to a fake Docker client) |
| `tests/api/` | Every route's contract with the services stubbed. Hidden data never appears in a response. Runner or tutor unavailable gives 503. Every OpenAPI property is camelCase. |
| `tests/api/` (accounts) | Sign-up, sign-in, sign-out and `me`. Sign-up closes after the first user unless `ALLOW_SIGNUP`. A wrong password and an unknown email give the same 401. The failed sign-in limit gives 429 with `Retry-After`. Every protected route returns 401 without a cookie. |
| `tests/integration/` | Repositories against a real migrated PostgreSQL: users and sessions (expiry, revoke on sign-out, cascade on user delete), draft upsert, attempts append, history filters and paging, status and progress derivation, tutor thread, and **isolation** (user B gets 404 or an empty list for user A's attempts, drafts and tutor messages). Migrations run `upgrade head`, `downgrade base`, `upgrade head` cleanly, and `alembic check` is clean. |
| `tests/sandbox/` | The real runner image. **Every exercise's `solution.py` is accepted and its `starter.py` is not.** An infinite loop times out and the container is gone afterwards. A memory bomb gives `memory_exceeded`. A fork bomb is contained. `socket.create_connection` fails. `os.getuid() != 0`. `os.environ` has no `LLM_`/`POSTGRES_` keys. `/var/run/docker.sock` and `/app/exercises` don't exist. Writing outside `/tmp` fails. A 10 MB print is truncated. Fake JSON printed to stdout cannot forge a result. |

Frontend: `npm run lint`, `npm run test` (vitest covering the API client, results panel rendering including the hidden summary, disabled Run/Submit and tutor states, and autosave) and `npm run build`.

E2E (`e2e/`, Playwright against the running compose stack, on a fresh database volume):
- sign up the first account, sign out, see sign-up closed, sign in again;
- an accepted submit;
- a wrong answer;
- a timeout (`while True: pass`);
- a syntax error;
- the tutor disabled with no key, with the rest still working;
- the runner unavailable (proxy stopped), with Run and Submit disabled and the message shown;
- the history: the attempts above appear on `/submissions/` and in the Attempts tab, and "Load into editor" restores an earlier attempt's code.

### 2.13 Accounts

Accounts follow the setup `viko-prelegal` built in VIKO-7, cut down for a single local owner.

- **Sign-up:** `{email, password}`. The email is trimmed, lowercased and checked for a basic shape. The password must be 8 to 128 characters and is hashed with Argon2 (`pwdlib`). A duplicate email gives 409. On success the user is signed in.
- **Sign-up is open only while the `users` table is empty**, unless `ALLOW_SIGNUP=true`. The service takes a transaction-scoped advisory lock (`pg_advisory_xact_lock`) before counting users, so two simultaneous first sign-ups can't both succeed. This is raw SQL because the lock is PostgreSQL-specific. A closed sign-up gives 403, and `GET /api/auth/status` tells the UI.
- **Sign-in:** a wrong password and an unknown email both give the same 401. An unknown email still runs a dummy hash check, so the timing doesn't reveal which emails exist. In-process sliding-window limit: 10 failed sign-ins per email per 15 minutes, then 429 with `Retry-After`.
- **Session:** a random `secrets.token_urlsafe(32)` token goes in the `practice_session` cookie: `httpOnly`, `SameSite=Lax`, `Path=/`, 30 days. Only its SHA-256 hash is stored, in `sessions`. Signing in deletes the user's expired sessions, and signing out deletes the current one. `CurrentUser` (in `api/dependencies.py`) reads the cookie with its own short database session.
- **CSRF:** `SameSite=Lax` and JSON-only request bodies are enough for a local app with one origin. `CORS_ORIGINS` may not contain `*`, because CORS allows credentials.
- **Password reset:** there's no email flow. `docker compose exec app python -m cli reset-password <email>` prompts for the new password with `getpass`, then deletes that user's sessions.
- **Not in v1:** email verification, password reset by email, OAuth, and per-user tutor or runner limits. Add those only if other people start using the app; §2.5's proxy risk would also need revisiting then.

### 2.14 Attempt history

Every Run and Submit is stored (`attempts` is append-only). Views show only Submits by default, with a toggle to include Runs.

**API:** one list endpoint serves both views.
- `GET /api/attempts?slug=&verdict=&kind=submit|run|all&before=<id>&limit=20` returns `{items, nextBefore}`. Items are newest first and paged by `id`; `limit` is at most 50.
- Each item is `{id, slug, title, difficulty, kind, verdict, passedCount, totalCount, durationMs, createdAt}`. The title and difficulty come from the catalog, and attempts whose slug has left the catalog are skipped.
- `GET /api/attempts/{id}` adds `code`, `sampleResults` and `hiddenSummary`.
- `GET /api/progress?tz=Europe/Nicosia` returns `{solvedByDifficulty: {easy, medium, hard}, totalByDifficulty, submits, streakDays}`. The streak counts consecutive days, ending today or yesterday, with at least one accepted submit, using the browser's IANA time zone (checked with `zoneinfo`; an invalid zone gives 422).

**Workspace Attempts tab:**
- One row per attempt: a verdict badge, Run or Submit, passed/total, runtime and a relative time ("3 min ago").
- Clicking a row opens a read-only detail view: the code in a read-only CodeMirror, the sample results (reusing the results panel component) and the hidden summary.
- **Load into editor** replaces the draft after a confirm step. That counts as an edit, so autosave keeps it.
- **Compare with current** shows a side-by-side diff with the current editor contents (`@codemirror/merge`).
- The list refreshes after every Run and Submit.

**`/submissions/` page:**
- A progress header: solved per difficulty as "4 / 6"-style counts, total submits and the streak.
- Filters for problem, verdict and the Submits/All toggle, all kept in the URL query.
- A table with the problem title (linking to the workspace), difficulty, verdict, passed/total, runtime and when. A **Load more** button follows `nextBefore`.
- Clicking a row opens the same detail view as the Attempts tab, with **Open in workspace**.

### 2.15 Exercise sources and the Exercism import

**Why Exercism and not the NeetCode 150:** the NeetCode 150 is a list of LeetCode problems. LeetCode's terms forbid scraping, and its statements and tests are copyrighted, so they are not copied into this repo. Exercism's [Python track](https://github.com/exercism/python) and [problem specifications](https://github.com/exercism/problem-specifications) are MIT licensed, so they can be copied, stored and changed. The notice is kept in `exercises/LICENSE-exercism`, and each `exercise.json` has a `source` block.

**`scripts/import_exercism.py`** (standard library only, safe to re-run) reads a local clone of the Python track. It **never imports or runs anything from the clone**: it parses each exercise's generated unittest file with `ast` and turns every test that is a stub call with literal arguments into a case:
- `assertEqual` and its variants become `expected`;
- `assertCountEqual` becomes `"compare": "unordered"`;
- `assertRaises` with a message check becomes `error`.

Tests that don't fit (class-based APIs, floats, custom asserts) are skipped and counted. The prompt joins the exercise's introduction, instructions and Python-specific notes, with Exercism's `~~~~exercism/note` fences turned into blockquotes. The track stub becomes `starter.py` and `.meta/example.py` becomes `solution.py`. The first 2 value cases are the samples and the rest are hidden. Difficulty maps the track's 1–10 scale to easy (1–3), medium (4–6) and hard (7–10). Topics, and per-exercise time limits above the 2 s default, come from the `CURATED` and `TIME_LIMITS_MS` tables in the script.

```bash
git clone --depth 1 https://github.com/exercism/python.git /tmp/exercism-python
python3 -I scripts/import_exercism.py /tmp/exercism-python     # rewrites only the curated slugs
```

**Curation:** 51 of the track's 144 practice exercises are imported. These are the interview-relevant, function-style, non-deprecated ones: hashing and strings, stack, binary search, sliding window, matrix, math, bit manipulation, parsing, DP, backtracking, trees, BFS and queues. They are excluded:
- songs and trivia (beer-song, two-fer, leap and similar);
- class-based APIs the function harness can't call yet (linked-list, binary-search-tree, circular-buffer, zipper);
- file-reading (grep);
- floats (darts);
- too few cases (eliuds-eggs).

**Verified 2026-12-17:** every imported `solution.py` passed all of its samples and hidden cases inside a `python:3.14-slim` container with no network, a read-only root, a non-root user, `cap_drop ALL` and memory and pids limits. The slowest case took 1.3 s (killer-sudoku-helper, now limited to 5 s). Phase 3's sandbox test suite repeats this for every exercise through the real runner.

**Class-based exercises (Phase 7):** script cases (§2.4) open up the class-based part of the track. The importer turns a test method into a script when it is a straight-line sequence of these statements:
- `x = Name(...)` or `x = x.method(...)` becomes a `let` step;
- a bare `x.method(...)` becomes a step;
- `self.assertEqual`, `assertIs` or `assertCountEqual` on a call chain, optionally wrapped in `repr()`, `str()`, `len()`, `bool()` or `list()`, becomes a step with a `view` and `expected`;
- `assertIn` and `assertNotIn` become a `contains` view;
- `assertTrue` and `assertFalse` become a `bool` view;
- `with self.assertRaises(...)` plus message checks becomes an `error` step;
- module constants used as arguments become `$ref`.

Expected values built from the exercise's own classes (`TreeNode(...)`, `Point(...)`) are converted to the serialised `{"__class__": ...}` form using the stub's `__init__` parameters, and the container check confirms each one. Tests that still don't fit go into hand-written case files in `scripts/exercism_manual/<slug>.json`, which the importer merges, or are left out and counted.

Target, about 35–40 more exercises (all must pass the container check, and each stays out if its important tests can't be expressed):

| Area | Exercises |
|---|---|
| Linked structures | `linked-list`, `simple-linked-list`, `circular-buffer` |
| Trees | `binary-search-tree`, `zipper`, `pov`, `tree-building`, `satellite` (already imported) |
| Graphs and grids | `word-search`, `connect`, `go-counting`, `dominoes`, `queen-attack`, `robot-simulator` |
| Design and state | `custom-set`, `clock`, `bank-account`, `grade-school`, `high-scores`, `matrix`, `kindergarten-garden`, `bowling`, `scale-generator`, `allergies`, `rest-api` |
| Validation and parsing | `luhn`, `phone-number`, `sublist`, `yacht`, `proverb`, `pascals-triangle`, `palindrome-products`, `relative-distance`, `save-the-cow` |

Still excluded, with reasons:
- randomness: `robot-name`, `simple-cipher` (random key);
- operator overloading and floats: `rational-numbers`, `complex-numbers`, `space-age`;
- callbacks: `react`;
- I/O wrappers: `paasio`;
- dates: `meetup`, `gigasecond`;
- refactoring katas: `ledger`, `markdown`;
- trivial: `hello-world`, `two-fer`.

**Original pattern exercises (Phase 10):** these fill the gaps Exercism doesn't cover, bringing the library to about 150 (§2.16).

### 2.16 Reaching about 150: original pattern exercises

**Target:** coverage of the 18 interview pattern categories that the NeetCode 150 uses as its *structure*. Category names and counts are not copyrightable, and **no LeetCode or NeetCode statement, example, test or name is copied or paraphrased**. Every original exercise has its own story, wording, data and slug.

| Pattern | Already covered (Exercism, Phase 7, seeds) | New originals | Original exercises (slug: gist) |
|---|---|---|---|
| Arrays & hashing | anagram, isogram, pangram, word-count, scrabble-score, tournament, poker, custom-set, high-scores, grade-school, merge-inventory-counts, group-customer-emails | 2 | `running-balance-queries`: O(1) net change between any two days of a ledger, using prefix sums. `longest-version-streak`: the longest run of consecutive version numbers in an unsorted release list, in O(n). |
| Two pointers | pythagorean-triplet | 4 | `ticket-code-palindrome`: is a ticket code a palindrome, ignoring punctuation and case, allowing one deletion? `pair-within-budget`: two sorted prices with the largest total not over a budget. `zero-sum-adjustments`: all unique triples of balance adjustments that sum to zero. `gutter-capacity`: rainwater held between roof segments of given heights. |
| Sliding window | series, largest-series-product, peak-request-window | 3 | `longest-unique-session`: the longest stretch of page views with no repeated page. `skills-covering-shift`: the shortest run of shifts covering every required skill with counts. `rolling-max-latency`: the maximum latency in every window of k requests, using a monotonic deque. |
| Stack | matching-brackets, forth | 3 | `next-warmer-reading`: for each sensor reading, how many readings until a higher one. `largest-billboard`: the largest rectangle under a skyline histogram. `undoable-editor`: an editor with type, delete, undo and redo (script). |
| Binary search | binary-search, square-root | 4 | `rotated-log-search`: find a timestamp in a sorted log rotated at an unknown point. `minimum-truck-capacity`: the smallest capacity that ships ordered parcels within d days (search on the answer). `sorted-seat-map`: find a value in a row- and column-sorted grid. `versioned-config-store`: `set(key, value, ts)` and `get(key, ts)` return the latest value at or before ts (script). |
| Linked lists | linked-list, simple-linked-list, circular-buffer | 5 | `reverse-playlist`: reverse a singly linked playlist iteratively. `loop-detector`: the index where a cycle starts, or -1. `drop-nth-from-end`: remove the nth node from the end in one pass. `merge-sorted-feeds`: merge k sorted linked feeds with a heap. `lru-session-cache`: O(1) `get` and `put` with eviction (script). |
| Trees | binary-search-tree, zipper, pov, tree-building, satellite | 7 | `org-chart-levels`: level-order traversal. `catalog-bst-check`: is the tree a valid BST? `kth-cheapest-item`: the kth smallest value in a BST. `common-manager`: the lowest common ancestor. `longest-reporting-chain`: the tree diameter. `best-route-sum`: the maximum path sum, with negative values. `org-chart-codec`: serialise a tree to a string and back (script round trip). |
| Tries | none | 3 | `autocomplete-index`: up to 3 lexicographic suggestions per typed prefix (script). `wildcard-dictionary`: add words and search with `.` wildcards (script). `grid-word-hunt`: every dictionary word in a letter grid, using a trie and DFS. |
| Heaps / priority queue | none | 5 | `kth-highest-score`: a scoreboard that reports the kth highest score as scores arrive (script). `nearest-depots`: the k nearest integer points to the origin. `cooldown-scheduler`: the minimum time to run tasks with a cooldown between tasks of the same type. `streaming-lower-median`: add numbers and query the lower median, using two heaps (script). `top-k-tags`: the k most frequent tags, with ties broken alphabetically. |
| Backtracking | alphametics, killer-sudoku-helper, dominoes | 3 | `budget-combinations`: every combination of reusable item prices that hits a budget exactly. `team-seating`: unique seatings where no two neighbours are from the same team. `n-guards`: count and list placements of n mutually non-attacking guards (queen moves). |
| Graphs | two-bucket, word-search, connect, go-counting | 4 | `island-survey`: count islands and the largest island's area. `course-prerequisites`: a topological order, or `[]` on a cycle. `spreading-outage`: minutes until every server fails, as failures spread to neighbours (multi-source BFS). `redundant-cable`: the cable whose removal leaves a tree (union-find). |
| Advanced graphs | none | 3 | `network-latency`: the time for a signal to reach every node (Dijkstra). `cheapest-wiring`: the minimum cost to connect all buildings (MST). `budget-flights`: the cheapest route with at most k stops (Bellman-Ford). |
| 1-D DP | change, book-store | 4 | `staircase-steps`: ways to climb with allowed step sizes, modulo 1e9+7. `house-heist-planner`: the maximum non-adjacent sum, with a circular-street flag. `message-decodings`: ways to decode a digit string under a custom code table. `longest-rising-trend`: the LIS length in O(n log n). |
| 2-D DP | knapsack | 4 | `grid-routes`: paths through a grid with blocked cells. `shared-subsequence`: the LCS length. `weighted-edit-cost`: edit distance with custom insert, delete and replace costs. `change-combinations`: the number of ways to make an amount. |
| Greedy | roman-numerals, book-store | 2 | `relay-reachability`: whether the last relay is reachable given jump ranges, and the minimum number of hops. `fuel-loop`: the starting station that completes a circular route. |
| Intervals | common-free-windows | 3 | `insert-maintenance-window`: insert into sorted, non-overlapping windows and merge. `rooms-needed`: the minimum number of rooms for a set of bookings (sweep line). `cancel-fewest-bookings`: the fewest cancellations that leave no overlaps. |
| Math & geometry | prime-factors, sieve, all-your-base, perfect-numbers, spiral-matrix, game-of-life, affine-cipher, sum-of-multiples, and others | 0 | Already well covered |
| Bit manipulation | secret-handshake, variable-length-quantity | 1 | `odd-badge-out`: every badge id appears twice except one; find it in O(1) space. |
| **Total** | about 94 after Phase 7 | **60** | **About 154** |

**Shared support types (`exercises/_support/`):** linked-list and tree exercises need node objects that JSON can't carry. Each support module defines the node class plus converters, and the harness loads the modules an exercise lists in `support` *before* the user's code.
- `linked_list.py`: `ListNode(val, next)`. `{"$list": [1, 2, 3]}` in `args` builds a chain, and `{"$list": [3, 0, 1, 2], "$cycleAt": 1}` builds one with a cycle. A returned `ListNode` is serialised back to `{"$list": [...]}`, stopping after 10,000 nodes so a cycle can't hang it.
- `tree.py`: `TreeNode(val, left, right)`. `{"$tree": [1, null, 2]}` uses level order with `null` gaps, and results are serialised back the same way.
- The starter code shows the class definition as a comment, because the real class comes from the support module. Expected values are written as `{"$list": ...}` and `{"$tree": ...}`, and comparison still happens outside the sandbox.

**Authoring workflow (per exercise):**
1. `python3 scripts/new_exercise.py <slug> --pattern <pattern>` scaffolds the folder: `exercise.json`, `prompt.md`, `starter.py`, `solution.py`, and an `_authoring/` folder (skipped by the catalog) holding `brute.py` and `generate.py`.
2. Write the original prompt (story, task, input and output, constraints, 2 worked examples), the starter signature, an **optimal** `solution.py` and an obviously-correct **brute force** `brute.py`.
3. `generate.py` defines hand-written edge cases (empty, single item, duplicates, negatives, limits) and a seeded random generator, including at least 1 performance-sized case.
4. `python3 scripts/build_cases.py <slug>` runs, **inside the locked-down container**:
   - the generator, to produce the inputs;
   - `solution.py` and `brute.py` on every case small enough for the brute force, failing on any disagreement;
   - `solution.py` alone on the performance cases.

   It then writes `samples.json` and `hidden.json`, and checks that `brute.py` times out on the performance case while `solution.py` passes it at least 5× faster than the limit. That makes the time limit separate the target complexity from the naive one.
5. The sandbox suite then requires `solution.py` to be accepted and `starter.py` to be rejected, as for every exercise.

**Quality bar:**
- at least 2 samples and at least 8 hidden cases, including the edge cases above;
- the expected time and space complexity is stated in a comment in `solution.py`, and the tutor never sees it;
- one original story per exercise, and no two exercises with the same story;
- a review checklist (originality, clarity, ambiguity, constraints that match the tests) ticked in the PR.

**Batches:** six PRs of about 10 exercises, each a Jira sub-ticket under Phase 10, in priority order for interviews.

---

## Part 3: Implementation checklist

Each phase is one Jira ticket and one PR, following the development process in `~/.claude/CLAUDE.md`:
1. Read the ticket.
2. Follow the 7 feature-dev steps.
3. Write unit and integration tests.
4. Run the `python-reviewer` agent on backend diffs.
5. Open a PR through the github connector.
6. Update CLAUDE.md.

Phase 2 adds accounts before any user data exists, so every table has `user_id` from the first migration. Phase 3 is the single complete vertical slice (exercise 1 end to end), and Phases 4 to 9 widen it.

### Phase 0: Project setup and Claude configuration
- [ ] Create the Jira project (or pick the key) and one ticket per phase below. Record the key and the tickets in `CLAUDE.md`.
- [ ] `git init` (`.gitignore` already copied from `viko-prelegal`), add a `.gitignore` (`.env`, `.venv/`, `node_modules/`, `frontend/out/`, `.next/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`), `.gitattributes` (`* text=auto`, `*.sh eol=lf`) and `.dockerignore`.
- [ ] Create the GitHub repository and push `main`.
- [x] Write `.env.example` (§2.10), copy it to `.env`, and confirm that `.env` is ignored.
- [x] Add `.claude/rules/database.md` with the schema from §2.6.
- [x] Add `.claude/rules/python-api-conventions.md` (§2.10).
- [x] Add `.claude/skills/openai/SKILL.md`, adapted for `LLM_BASE_URL`/`LLM_MODEL`/`LLM_API_KEY` (§2.8).
- [x] Import 51 Exercism exercises with `scripts/import_exercism.py` and verify every reference solution in a locked-down container (§2.15).
- [ ] Update `CLAUDE.md`: point to this plan, add an implementation status table with ticket, goal, status and PR, a "Decisions and local setup" section (PostgreSQL, Next.js, port 8002), and the commands as they come to exist.

### Phase 1: Foundation (backend, database, frontend shell, Docker)
- [ ] `backend/`: `uv init`, Python 3.14. Add the dependencies `fastapi`, `uvicorn`, `sqlalchemy`, `alembic`, `psycopg[binary]`, `pydantic`, `litellm`, `docker`, `pwdlib[argon2]`. Add the dev dependencies `pytest`, `httpx`, `ruff`, `mypy` and `testcontainers[postgres]`. Copy the ruff, mypy and pytest config from `viko-prelegal/backend/pyproject.toml`, adding the `sandbox` marker.
- [ ] `main.py` `create_app()`: `/api` router, JSON 404 for unknown `/api/*` paths, and the static frontend mounted at `/`.
- [ ] `exceptions.py`, `services/models.py` with `CamelModel`, and `api/schemas.py`.
- [ ] `repositories/database.py` (engine from `DATABASE_URL`, session factory), the `DbSession` dependency, and `repositories/models.py` `Base` with the naming convention.
- [ ] `alembic init migrations`. Set up `env.py` per the `alembic-migrations` skill (`DATABASE_URL`, `compare_type=True`, model imports).
- [ ] First migration: the `users`, `sessions`, `drafts`, `attempts` and `tutor_messages` tables exactly as in `.claude/rules/database.md`. Review the autogenerated file by hand.
- [ ] `GET /api/health` with a database ping.
- [ ] `frontend/`: Next.js app with `output: "export"`, the base layout, a placeholder library page, `lib/api.ts`, vitest and eslint.
- [ ] `Dockerfile`, `backend/entrypoint.sh` (`alembic upgrade head`, then `exec uvicorn`) and `compose.yaml` with `db` and `app`. The `docker-proxy` service comes in Phase 3.
- [ ] Add the six `scripts/` (start and stop for mac, linux and windows), with the runner build step stubbed until Phase 3.
- [ ] Tests: API health and JSON 404, the OpenAPI camelCase test, and the integration migration round trip with `alembic check`.
- [ ] Verify: `scripts/start-mac.sh` brings the stack up healthy, `http://localhost:8002` serves the shell, a restart keeps the volume, and `scripts/stop-mac.sh` stops it.
- [ ] Run `python-reviewer`, fix what it finds, open the PR and update `CLAUDE.md`.

### Phase 2: Accounts (§2.13)
- [ ] `services/auth.py`: normalise the email, check the password length, hash and verify with pwdlib Argon2, run a dummy verify for unknown emails, and create and revoke sessions (store the SHA-256 of the token).
- [ ] Sign-up rule: open while `users` is empty or `ALLOW_SIGNUP=true`, under `pg_advisory_xact_lock`. 403 when closed, 409 for a duplicate email.
- [ ] `services/rate_limit.py`: an in-process sliding window of 10 failed sign-ins per email per 15 minutes, giving 429 with `Retry-After`. The limiter lives on `app.state` so tests can swap it.
- [ ] `repositories/user.py` and `repositories/session.py` (create, find by token hash with no expired rows, delete current, delete expired).
- [ ] `api/auth.py`: `status`, `sign-up`, `sign-in`, `sign-out` and `me`, with the `practice_session` cookie (`httpOnly`, `SameSite=Lax`, 30 days).
- [ ] `CurrentUser` dependency in `api/dependencies.py`, applied to every router except health and auth. A `signed_in` API-test fixture overrides it.
- [ ] `backend/cli.py reset-password <email>` (`getpass`), which deletes that user's sessions.
- [ ] `ALLOW_SIGNUP` in `.env.example` and `compose.yaml`.
- [ ] Frontend: the `/login/` and `/signup/` forms, a `useSession` hook backed by `/api/auth/me`, a redirect to `/login/` on 401, and the header with email and Sign out.
- [ ] Tests: unit (normalisation, password rules, limiter); API (every §2.12 accounts case, and 401 on protected routes); integration (session expiry, revoke, cascade, concurrent first sign-up); vitest (forms, redirect, closed sign-up).
- [ ] Verify in the browser on a fresh volume: sign up, reload (still signed in), sign out, see `/signup/` closed, sign in. Then run the reset script.
- [ ] Run `python-reviewer`, fix what it finds, open the PR and update `CLAUDE.md`.

### Phase 3: Vertical slice, exercise 1 end to end (without the sandbox hardening polish)
- [ ] Write `exercises/merge-inventory-counts/` with all six files: original prompt, examples, constraints, at least 2 samples and at least 8 hidden cases covering edge cases (empty input, a threshold tie, duplicate SKUs, zero counts).
- [ ] `services/catalog.py`: load and validate every folder at startup (§2.4), including the 51 imported exercises, and keep the catalog on `app.state`. Startup fails on any invalid exercise.
- [ ] `GET /api/exercises` (with filters and derived status) and `GET /api/exercises/{slug}` (no hidden data in the schema).
- [ ] `runner/Dockerfile` and `runner/harness.py`: read the stdin payload, `exec` the code into a fresh namespace, call each case's `function(*args)` with the per-case timer, report raised exceptions as `{type, message}`, capture stdout/stderr per case, and write the results to fd 3.
- [ ] `services/sandbox.py`: create, write stdin, wait with a wall clock, read, and remove in `finally`, with all of the §2.5 settings in one place.
- [ ] `services/judge.py`: syntax pre-check, the `exact`/`unordered` comparison (per case or per exercise), expected-exception cases, per-case statuses, verdict precedence, and the hidden summary.
- [ ] `POST /run` and `POST /submit`, saving the draft and the attempt for the current user in one transaction. `PUT /draft`, plus a basic `GET /api/attempts?slug=` and `GET /api/attempts/{id}` for the Attempts tab (Phase 6 completes them).
- [ ] `GET /api/runner/status`. Run and Submit return 503 when the runner is unavailable.
- [ ] Frontend: the library page (list, filters, status) and the workspace (prompt pane, CodeMirror editor, Run/Submit, results panel, autosave, runner-unavailable state, a basic Attempts tab with a list and "Load into editor").
- [ ] Start scripts build the runner image. Add the `docker-proxy` service and switch the app to `DOCKER_HOST`.
- [ ] Tests: unit (catalog, judge, verdicts, container kwargs), API (run, submit, hidden leak, 503), integration (repositories, status) and sandbox (solution accepted, starter not, timeout, non-root, no network).
- [ ] Verify in the browser: open exercise 1, run the starter (fails), submit the solution (accepted), reload (draft kept, status solved).
- [ ] Run `python-reviewer`, fix what it finds, open the PR and update `CLAUDE.md`.

### Phase 4: Sandbox hardening and limits
- [ ] Apply and test every row of the §2.5 settings table: memory, swap, pids, nofile, fsize, read-only root, `/tmp` tmpfs `noexec`, `cap_drop ALL`, `no-new-privileges` and an empty environment.
- [ ] Output caps: 4 KB per case for stdout, 512 KB total read. Oversized or malformed result lines give `runner_error`.
- [ ] Prove that results can't be forged: user code that prints fake result JSON to stdout, or writes to fd 1 or 2, does not affect the results on fd 3.
- [ ] Concurrency semaphore (2), with the queue wait counted toward the timeout.
- [ ] Container cleanup on every path, tested by listing containers with the runner label after each sandbox test.
- [ ] Map an OOM kill to `memory_exceeded` and a wall-clock kill to `timeout` for the cases that never reported.
- [ ] Restrict the `docker-proxy` to the endpoints the app uses (check the proxy's flags in its docs) and confirm that the app container has no `/var/run/docker.sock`.
- [ ] Complete the sandbox test suite (§2.12).
- [ ] Run `python-reviewer`, fix what it finds, open the PR and update `CLAUDE.md` (record the accepted proxy risk).

### Phase 5: AI tutor
- [ ] `services/tutor.py`: settings from `LLM_*`, the `_complete` boundary, the context builder (§2.8) and per-action system prompts.
- [ ] Repository and endpoints for tutor messages. `GET /api/tutor/status`. 503 without a key, 502 on a provider error.
- [ ] Prompts: a hint is one small step, a review covers reasoning, edge cases, readability and Big-O, a mock interview asks one question at a time and waits, and only the `solution` action allows a full solution.
- [ ] `GET /api/exercises/{slug}/solution` and the "Show full solution" confirm flow.
- [ ] Frontend Tutor tab: the action buttons, the conversation with Markdown and code blocks, the chat box, "New conversation", the disabled state without a key, and a pending indicator.
- [ ] Tests: the sentinel test showing hidden data never reaches messages; that context includes only the latest sample results; that mock mode persists across chat turns; that the API works with the tutor disabled. All tests stub `_complete`.
- [ ] Manual smoke test with a real key: a hint doesn't reveal code, a review mentions complexity, and the mock interview asks one question at a time. Record the chosen model in `CLAUDE.md`.
- [ ] Run `python-reviewer`, fix what it finds, open the PR and update `CLAUDE.md`.

### Phase 6: Attempt history (§2.14)
- [ ] Complete `GET /api/attempts` with the `slug`, `verdict` and `kind` filters, `before`/`limit` paging, and catalog titles (skipping slugs that have left the catalog).
- [ ] `GET /api/attempts/{id}` returns the full detail, and another user's attempt gives 404.
- [ ] `GET /api/progress?tz=`: solved and total counts by difficulty, submits, and a streak in the browser's time zone (422 for an invalid zone).
- [ ] Shared frontend `AttemptDetail`: read-only CodeMirror, the reused results panel, the hidden summary, **Load into editor** (with confirm) and **Compare with current** (`@codemirror/merge`).
- [ ] Workspace Attempts tab: verdict badges, relative times, the Submits/All toggle, and a refresh after each Run and Submit.
- [ ] `/submissions/` page: the progress header, filters kept in the URL, the table, **Load more**, and the detail view with **Open in workspace**.
- [ ] Tests: API (filters, paging, `nextBefore` at the end, 404 for another user, hidden data never in items or detail); integration (the index-backed queries, the streak across a time-zone boundary); vitest (the detail view, the toggle, Load more).
- [ ] Verify in the browser: after several runs and submits on two problems, both views show them correctly and loading an old attempt restores its code.
- [ ] Run `python-reviewer`, fix what it finds, open the PR and update `CLAUDE.md`.

### Phase 7: Class-based exercises (script cases, §2.4 and §2.15)
- [ ] Catalog: model the case union (value, exception, script) with Pydantic discriminators, rename `functions` to `exports`, and validate script names against `exports` and earlier `let` variables.
- [ ] Harness: run scripts in one namespace per case, with `call` path resolution, `args: null` attribute reads, `then` chains, `let`, `$ref` and the `view` operations. Serialise results (tuples, sets, user-class instances, `__repr__` fallback). Stop at the first raise.
- [ ] Judge: per-step comparison outside the sandbox, an expected raise versus an unexpected one, the first failing step in the result, and verdict precedence unchanged. The hidden summary still counts cases only.
- [ ] Frontend: render scripts as Python in the Description examples, the sample cases and the results panel, and highlight the failing step.
- [ ] Tutor context: render sample scripts as Python, with hidden scripts still excluded (extend the sentinel test to scripts).
- [ ] Importer: convert test methods to scripts (§2.15), rewrite `functions` as `exports`, support `assertIn`, `assertNotIn`, `assertTrue` and `assertFalse`, convert `TreeNode`/`Point` expected values, merge `scripts/exercism_manual/<slug>.json`, and extend `CURATED` with the class-based list and topics.
- [ ] Re-import, then run the sandbox suite: every `solution.py` is accepted and every `starter.py` is not, across all imported exercises (the original 51 included). Record the final count and any exclusions in §2.15.
- [ ] Tests: unit (script validation, serialisation, the `view` operations, `$ref`, judge step logic); sandbox (a script that mutates state across steps, a raise in the middle of a script, a script timeout, and user code that tries to tamper with the serialiser); vitest (script rendering).
- [ ] Run `python-reviewer`, fix what it finds, open the PR and update `CLAUDE.md`.

### Phase 8: Remaining exercises
- [ ] `group-customer-emails`, with 6 files, at least 2 samples and at least 8 hidden cases.
- [ ] `common-free-windows`, with 6 files, at least 2 samples and at least 8 hidden cases.
- [ ] `peak-request-window`, with 6 files, at least 2 samples and at least 8 hidden cases.
- [ ] `round-robin-jobs`, with 6 files, at least 2 samples and at least 8 hidden cases.
- [ ] `settle-transactions`, with 6 files, at least 2 samples and at least 10 hidden cases (duplicates, overdrafts, out-of-order timestamps, transfers to unknown accounts).
- [ ] Each one: the reference solution is accepted and the starter is not (sandbox suite), and the prompt is original wording.
- [ ] Each one: a hidden case includes a performance-sized input that an O(n²) approach times out on, where the topic calls for it.
- [ ] Confirm that adding them needed no application code changes (the diff touches only `exercises/`).
- [ ] Open the PR and update `CLAUDE.md`.

### Phase 9: End-to-end verification and documentation
- [ ] Playwright `e2e/` scenarios (§2.12): accounts, accepted, wrong answer, timeout, syntax error, tutor disabled, runner unavailable, history, and a class-based exercise (an accepted script and a failing step).
- [ ] Run the full check suite: backend lint, mypy and all pytest markers; frontend lint, test and build; e2e.
- [ ] Write a minimal `README.md` with the prerequisites (Docker), `cp .env.example .env`, the start and stop scripts, the URL, creating your account (sign-up closes after the first one, and `ALLOW_SIGNUP` reopens it), the password reset command, how to enable the tutor (OpenAI or OpenRouter), and **how to add an exercise** (folder layout, case format, compare modes, then running the sandbox tests).
- [ ] Final `CLAUDE.md` update: status table, commands, decisions and gotchas.
- [ ] Open the PR.

### Phase 10: Original pattern exercises, towards about 150 (§2.16)

**Setup**
- [ ] Add the §2.16 topics to `services/models.py`, add the `pattern` field (required from this phase), and add a coverage test that counts exercises per pattern against the §2.16 targets. The test lists the gaps and fails until the last batch.
- [ ] `exercises/_support/linked_list.py` and `tree.py`: node classes, the `$list`/`$cycleAt`/`$tree` builders, and cycle-safe serialisers. The harness loads `support` modules before user code. Validate `support` names in the catalog.
- [ ] Render `$list` and `$tree` values readably in the UI (`1 → 2 → 3`, and level-order trees as a list) and in tutor context.
- [ ] `scripts/new_exercise.py` (scaffold) and `scripts/build_cases.py` (generate in the container, cross-check against the brute force, check the timing margin, write the case files).
- [ ] Tests: unit (support builders and serialisers, including cycles; catalog `_` skipping); sandbox (a linked-list exercise and a tree exercise end to end; user code that redefines `ListNode` still gets support-built inputs); a `build_cases.py` dry run on a fixture exercise.
- [ ] Document the authoring workflow in the README's "Add an exercise" section.

**Batch A: arrays, two pointers, sliding window (9)**
- [ ] `running-balance-queries`, `longest-version-streak`
- [ ] `ticket-code-palindrome`, `pair-within-budget`, `zero-sum-adjustments`, `gutter-capacity`
- [ ] `longest-unique-session`, `skills-covering-shift`, `rolling-max-latency`

**Batch B: stack, binary search, bits (8)**
- [ ] `next-warmer-reading`, `largest-billboard`, `undoable-editor`
- [ ] `rotated-log-search`, `minimum-truck-capacity`, `sorted-seat-map`, `versioned-config-store`
- [ ] `odd-badge-out`

**Batch C: linked lists, heaps (10)**
- [ ] `reverse-playlist`, `loop-detector`, `drop-nth-from-end`, `merge-sorted-feeds`, `lru-session-cache`
- [ ] `kth-highest-score`, `nearest-depots`, `cooldown-scheduler`, `streaming-lower-median`, `top-k-tags`

**Batch D: trees, tries (10)**
- [ ] `org-chart-levels`, `catalog-bst-check`, `kth-cheapest-item`, `common-manager`, `longest-reporting-chain`, `best-route-sum`, `org-chart-codec`
- [ ] `autocomplete-index`, `wildcard-dictionary`, `grid-word-hunt`

**Batch E: backtracking, graphs, advanced graphs (10)**
- [ ] `budget-combinations`, `team-seating`, `n-guards`
- [ ] `island-survey`, `course-prerequisites`, `spreading-outage`, `redundant-cable`
- [ ] `network-latency`, `cheapest-wiring`, `budget-flights`

**Batch F: DP, greedy, intervals (13)**
- [ ] `staircase-steps`, `house-heist-planner`, `message-decodings`, `longest-rising-trend`
- [ ] `grid-routes`, `shared-subsequence`, `weighted-edit-cost`, `change-combinations`
- [ ] `relay-reachability`, `fuel-loop`
- [ ] `insert-maintenance-window`, `rooms-needed`, `cancel-fewest-bookings`

**Each batch:**
- [ ] Every exercise follows the §2.16 workflow, and `build_cases.py` passes, including the brute-force cross-check and the timing margin.
- [ ] The sandbox suite accepts every `solution.py` and rejects every `starter.py`.
- [ ] The originality and clarity review checklist is ticked in the PR. Each batch is one PR, Jira sub-ticket and `CLAUDE.md` update.

**Done when**
- [ ] The coverage test passes for all 18 patterns, the library holds about 150 exercises, and the library's group-by-pattern view shows the counts.

### Later (not in v1)
- [ ] Per-exercise notes and a spaced-repetition review queue.
- [ ] More compare modes (float tolerance, a custom checker script run outside the sandbox).
- [ ] Opening the app to other people: email verification and reset by email, per-user tutor and runner limits, `COOKIE_SECURE` behind HTTPS, and stronger runner isolation than the socket proxy.
