# Viko Coding Practice: Spec and Plan

A local-first Python coding interview practice app. You open a problem, write Python in the browser, run sample tests, submit against hidden tests, review past attempts, and ask an AI tutor for help without being handed the answer.

The spec comes first, then the phased implementation checklist. Tick the checkboxes as work is done.

---

# Spec

## 1. Overview

- **Problem library:** filter by difficulty, topic and pattern. Each problem shows its prompt, examples, constraints and Python starter code. Exercises and their tests are version-controlled files, so adding one never needs an application code change.
- **Editor and runner:** the prompt sits next to a Python editor. **Run** checks the sample cases, and **Submit** checks the samples and the hidden cases. Results show pass and fail, syntax errors, exceptions and timeouts. Hidden cases are summarised without their inputs or expected outputs. The latest draft and every attempt are saved.
- **Sandbox:** submitted code runs in a separate, restricted Docker container. If the runner is unavailable, Run and Submit are disabled and a setup message is shown.
- **AI tutor:** "Give me a hint", "Review my attempt" and "Mock interview", plus a chat box for follow-up questions. It reveals a full solution only on an explicit request. It never sees the hidden tests. The provider is configurable, and the app works without one.
- **Accounts:** email and password, for a single local owner.
- **Attempt history:** per problem, and across all problems with a progress summary.
- **Timed test mode:** practice has no clock by default. A timed test lets you check that you can solve an exercise on your own within a time limit.

**Versions:**

| Version | Scope | Exercises |
|---|---|---|
| **v1** | The complete app: library, editor and runner, sandbox, accounts, attempt history, timed test mode and end-to-end tests | The 51 imported function-style exercises |
| **v2** | Core pattern exercises, then class-based exercises through script cases | 8 original and 33 more imported, 92 in total |
| **v3** | Original pattern exercises with shared list and tree types, then solution explanations, the essentials course and the AI tutor | 106 more, 198 in total |

Features marked v2 or v3 in this spec are designed now, so the v1 formats don't change later, but they are built in their version.

## 2. Stack

| Layer | Choice |
|---|---|
| Backend | `backend/`: a uv project with Python 3.14 and FastAPI, served by Uvicorn through an app factory (`main:create_app --factory`) |
| Database | PostgreSQL 17 (`postgres:17-alpine`), SQLAlchemy 2.x (sync, psycopg 3) mapped models, Alembic migrations in `backend/migrations/` |
| LLM | LiteLLM `completion()` against any OpenAI-compatible endpoint |
| Sandbox | A `runner/` image (Python 3.14 slim plus a supervisor and a harness), started per Run or Submit by a small runner service, the only part that reaches Docker |
| Frontend | `frontend/`: Next.js static export served by FastAPI, CodeMirror 6 (`@uiw/react-codemirror`, `@codemirror/lang-python`, `@codemirror/merge`), `react-resizable-panels`, `react-markdown`, the Geist font, vitest |
| Packaging | A multi-stage `Dockerfile`, and `compose.yaml` with the `db`, `runner` and `app` services |
| Port | `127.0.0.1:8002` |

## 3. Repository layout

```
.
├── .claude/rules/{database.md, python-api-conventions.md}   .claude/skills/openai/SKILL.md
├── .env.example  compose.yaml  Dockerfile
├── exercises/
│   ├── <slug>/                 # one folder per exercise (§4)
│   ├── _support/               # shared helper types (§4)
│   ├── favourites.json         # the slugs of the interview favourites (§4)
│   ├── course.json  _lessons/  # the essentials course and its lessons (§17)
│   └── LICENSE-exercism
├── runner/  Dockerfile  supervisor.py  harness.py
├── backend/
│   ├── main.py  cli.py  exceptions.py  alembic.ini  entrypoint.sh  pyproject.toml
│   ├── api/           # health, auth, exercises, attempts, runner, tutor; schemas.py; dependencies.py
│   ├── services/      # auth, rate_limit, catalog, explanation, favourites, course, sections, judge, sandbox, remote_sandbox, syntax, compile_code, draft, attempts, text, progress, timed_run, tutor, tutor_context, tutor_prompts, python_text; models.py
│   ├── repositories/  # models.py, database.py, user, session, draft, attempt, tutor_message
│   ├── runner_service/ # the only code that reaches Docker, run as its own container (§5)
│   ├── authoring/     # tools for writing exercises (§12), not in the Docker image
│   ├── migrations/
│   └── tests/{unit,api,integration,sandbox}/  helpers.py
├── frontend/
├── e2e/                        # Playwright
└── scripts/  start-*/stop-* (mac, linux, windows)  import_exercism.py  exercism_scripts.py  exercism_fixes.py  exercism_samples.py  exercism_extra_cases.py  new_exercise.py  build_cases.py
```

## 4. Exercise format

Each exercise is a folder under `exercises/`. The backend loads and validates every folder at startup with Pydantic (`extra="forbid"`) and refuses to start if one is invalid, naming the file and field. Folders whose names start with `_` or `.` are not exercises; they are never served or sent anywhere.

```
exercises/<slug>/
├── exercise.json   # metadata
├── prompt.md       # problem statement
├── starter.py      # starter code shown in the editor
├── solution.py     # reference solution: used by tests and "Show solution", never sent to the AI
├── explanation.md  # how the solution works: shown with it, never sent to the AI
├── dry_run.json    # the solution drawn step by step on each sample: built, never edited by hand
├── samples.json    # visible cases: shown in the UI, used by Run and Submit
├── hidden.json     # hidden cases: used only by Submit, never sent to the browser or the AI
└── _authoring/     # optional: brute.py and generate.py for original exercises (§12)
```

**`explanation.md`** has six sections, always with these headings and in this order: Idea, How the code works, Why it is correct, Complexity, Edge cases and easy mistakes, Other approaches. Startup fails if a section is missing or empty. We write it for the imported exercises too, and a re-import keeps it.

**`dry_run.json`** holds one dry run per sample case, in sample order: headed sections of figures (`row`, `grid`, `tree`, `graph`, `table`, `text`, `code`, `legend`) whose boxes have a colour. The app draws them after Show solution, beside the explanation. `scripts/build_dry_runs.py <slug>` builds it from `_authoring/dry_run.py`, whose `dry_run` takes a sample's arguments (after the function's name, if the samples call more than one) or the steps of its script, and returns `(answer, sections)`. `trace` and `play` run the real solution there and note its variables, and nothing is written unless the answer is the expected one. A section with pictures starts with the lines of `solution.py` that lead to them. The builder checks that they are copied from there and that no two sections show the same ones. Every dry run opens with "The idea", in plain words for somebody who is not senior, and closes with "Time and space", which explains both complexities, and "Remember this". The sandbox suite checks that every file is up to date. Dry runs show the visible samples only, never hidden cases, and are never sent to the AI. Startup fails if the file is missing or does not have one dry run per sample.

**`exercises/favourites.json`** lists the slugs of the interview favourites: the exercises for problems that are often asked in interviews. It is separate from the pattern, and from `exercise.json`, which a re-import replaces. Startup fails if it names an exercise twice or one that doesn't exist.

`exercise.json` (camelCase):

```json
{
  "slug": "binary-search",
  "title": "Binary Search",
  "difficulty": "easy",
  "topics": ["binary-search"],
  "pattern": "binary-search",
  "entrypoint": "find",
  "exports": ["find"],
  "support": [],
  "constraints": [],
  "examples": [{"input": "find([1, 3, 4, 6, 8, 9, 11], 6)", "output": "3", "explanation": null}],
  "compare": "exact",
  "timeLimitMs": 2000,
  "order": 118,
  "source": {"name": "Exercism", "url": "https://github.com/exercism/python/tree/main/exercises/practice/binary-search", "license": "MIT", "originalSource": "Wikipedia", "originalSourceUrl": "https://en.wikipedia.org/wiki/Binary_search_algorithm"}
}
```

| Field | Rules |
|---|---|
| `slug` | Equals the folder name, and is unique |
| `difficulty` | `easy`, `medium` or `hard` |
| `topics` | From the fixed list in `services/models.py`: `dictionaries`, `grouping`, `sorting`, `intervals`, `sliding-window`, `queues`, `simulation`, `strings`, `math`, `stack`, `recursion`, `binary-search`, `dynamic-programming`, `backtracking`, `greedy`, `matrix`, `bit-manipulation`, `parsing`, `trees`, `graphs`, `two-pointers`, `prefix-sums`, `linked-lists`, `heaps`, `tries`, `union-find`, `topological-sort`, `shortest-paths`, `design` |
| `pattern` | One of the 18 pattern categories (§12): `arrays-hashing`, `two-pointers`, `sliding-window`, `stack`, `binary-search`, `linked-lists`, `trees`, `tries`, `heaps`, `backtracking`, `graphs`, `advanced-graphs`, `dp-1d`, `dp-2d`, `greedy`, `intervals`, `math-geometry`, `bit-manipulation`. |
| `entrypoint` | The default function. `exports` lists every top-level name the cases use (functions, classes, constants), and all of them must be defined in both `starter.py` and `solution.py`. |
| `support` | Shared helper modules from `exercises/_support/` (`linked_list`, `tree`), loaded before the user's code |
| `examples` | `explanation` may be `null`. `constraints` may be empty. |
| `compare` | `exact` (deep equality after a JSON round trip, so a tuple equals a list) or `unordered` (the top-level list is compared as a multiset) |
| `source` | `null` for original exercises. For imported ones: `{name, url, license, originalSource, originalSourceUrl}`, shown as an attribution line under the prompt. |

**Cases.** `samples.json` and `hidden.json` are JSON arrays with one case per line. The samples call every function that the starter leaves empty, so Run notices a missing one. There are at least 2 samples, all value cases, and at least 3 hidden cases (8 for original exercises).

| Case | Shape |
|---|---|
| Value | `{"args": {"param": value, ...}, "expected": value}` |
| Exception | `{"args": {...}, "error": {"type": "ValueError", "message": "..." \| null}}`. The class name must match (`Exception` accepts any exception), and `args[0]` must too unless `message` is `null`. |
| Script | `{"script": [step, ...]}`, for class-based exercises (below; v2) |

- **Optional fields on value and exception cases:**
  - `"function": "decode"` calls another exported function instead of `entrypoint`;
  - `"compare": "unordered"` overrides the exercise's comparison mode.
- **Arguments:** `args` lists the parameters in signature order, and the harness passes them positionally, so renaming a parameter doesn't break a test. Values are plain JSON, a support value (`$list`, `$tree`), or `{"$ref": "NAME"}` for an exported name.

**Script steps (v2).** Each step is one line of Python, run in order in a namespace that holds the solution's names and is fresh for each case.

| Field | Meaning |
|---|---|
| `run` | A Python statement or expression: `"lst = LinkedList()"`, `"lst.push(11)"`, `"str(clock + 3)"`, `"territories[WHITE]"` |
| `expected` | The expected serialised value of the expression. `null` expects `None`. |
| `error` | `{"type", "message"}`: the step must raise this. `message` may be `null`, as in an exception case. |

- A step has `expected`, `error` or neither. A step with neither must not raise, and a step with `expected` must be an expression.
- At startup the catalog checks that every step is valid Python and uses only `exports`, the exercise's support classes, names set by earlier steps and builtins.
- Values of the user's own classes are compared inside the step (`"point == Point(0, 0)"`, expected `true`), so the class's own `__eq__` decides.

```json
{"script": [
  {"run": "lst = LinkedList()"},
  {"run": "lst.push(11)"},
  {"run": "lst.pop()", "expected": 11},
  {"run": "lst.pop()", "error": {"type": "IndexError", "message": "List is empty"}}
]}
```

**Serialisation of results** (done by the harness):

| Result | Becomes |
|---|---|
| JSON types | Unchanged |
| Tuples | Lists |
| Sets | Sorted lists |
| Support types | `{"$list": [...]}` or `{"$tree": [...]}` |
| Instances of the user's own classes | `{"__class__": "Point", <public attributes>}` |
| Anything else | `{"__repr__": "..."}` |

**Support types (`exercises/_support/`):**
- **`linked_list.py`:** `ListNode(val, next)`. In `args`, `{"$list": [1, 2, 3]}` builds a chain, and `{"$list": [3, 0, 1, 2], "$cycleAt": 1}` builds one with a cycle. A returned list that loops is written the same way, so a cycle can't hang it.
- **`tree.py`:** `TreeNode(val, left, right)`, built from `{"$tree": [1, null, 2]}` in level order with `null` gaps, and none at the end. A result in which one node appears twice is not a tree, and never passes.
- **Both:** they can be nested in lists, such as a list of linked lists. Their values are plain. An empty one is `None`, so it is expected as `null`. The catalog checks every `$list` and `$tree` at startup.
- **In the starter:** the class definition appears as a comment, because the real class comes from the support module. A user who uncomments it, and may add methods, gets nodes of their own class.

**Rendering:** the UI and the tutor show a script as its lines of Python (`lst = LinkedList()`, `lst.pop()  # expected 11`), a list as `1 → 2 → 3` (a single node as `1 → None`, and a cycle with `(back to node 2)` at the end), and a tree in level order as `tree [1, None, 2]`. A failing sample shows its first failing step.

## 5. Sandbox runner

**Run and Submit flow.** The app checks that the runner is available first, so an unavailable runner gives 503 even for code with a syntax error.

1. **Syntax check in the app.** The app enforces a 20 KB code limit, then compiles the code, which executes nothing, in a separate process with its own limits (256 MB of memory, 5 s of CPU), because a few hundred bytes can take gigabytes to compile. Anything that doesn't compile returns `syntax_error` with its line and column where known, and no container starts. This includes `return` outside a function, NUL characters and source too complex to compile within those limits.
2. **Build the payload:** `{code, timeLimitMs, support, cases}`, where `support` holds the source of each support module.
   - Value and exception cases are sent as `{index, function, args}`.
   - Script cases are sent as `{index, script}`, where `script` lists `{run, value}`: the line, and whether its value is needed. No `expected` or `error` is sent.
   - Run sends the samples; Submit sends the samples and the hidden cases.
   - **Expected outputs never enter the sandbox.** The one exception is a script line that compares with an object of the user's own class, such as `point == Point(2, 0)`: the line itself holds the answer, and the class's own `__eq__` decides. Prefer a plain value wherever there is one.
3. **Start the container.** A fresh container from `coding-practice-runner:latest`, with the settings below, receives the payload on stdin. The runner service attaches to stdin before the start, sends the payload and closes its side, so it is read to the end before any user code runs.
4. **Run the cases.** Two processes run in the container. The **supervisor** is the first process: it holds the payload, gives the harness one case at a time, measures the run time and writes the results. The **harness** runs the user's code in a process of its own, so that code can't see the cases still to come, and can't open, signal or read the supervisor. The harness loads the support modules, executes the code in a fresh module named `solution`, and runs each case under a per-case timer.
   - If executing the code itself fails or times out, that is reported on the first case with `loadFailed: true`, nothing else runs, and the judge counts every later case as not run.
   - Otherwise, output printed while the code loads is added to the start of the first case's output, within the same 4 KB.
   - The harness answers the supervisor on fd 3 and redirects fds 1 and 2 into the per-case capture. The supervisor writes the results to the container's stdout.
   - Every request has a random id, and an answer without it, or anything else on fd 3, makes the run a `runner_error`.
   - **Known limit:** the user's code shares a process with the harness, so it can answer the cases itself, and a thread it leaves running can read a later case's arguments. It gains nothing, because the expected outputs never enter the sandbox.
   - Each result is `{index, status: ok|error|timeout, value | steps, stdout, error: {type, message, line, traceback}, durationMs, loadFailed?}`, where `message` is `str(args[0])`.
   - A script carries on after a step that raises, because a later step may check the state. The judge decides from the first failing step.
   - The harness stops its own code at the limit. If it doesn't answer within another 0.5 s, the supervisor reports the timeout.
   - The run stops after the first case that times out, so an infinite loop costs one case limit rather than all of them. The remaining cases are reported as not run.
   - A process that exits early (`os._exit`) gives a `runtime_error` on the first case without a result. Nothing reported after the case that ended the run counts.
5. **Judge outside the sandbox.** The app discards malformed or oversized output as a `runner_error`.
   - A value case compares `value` with `expected` using the case's or the exercise's `compare` mode.
   - An exception case passes only on a matching raise. A value case that raises is a runtime error, and an exception case that returns is a wrong answer.
   - A script passes when every step with `expected` or `error` matches and no other step raised. Its result names the first failing step. A script that timed out never passes, even if the code swallowed the timeout and every step has a result.
6. **Clean up.** The container is always removed, in `finally`.

A Docker failure at any point gives a 503, and saves neither the draft nor the attempt.

**Container settings** (all in `runner_service/container.py`):

| Limit | Setting |
|---|---|
| Network | `network_mode="none"` |
| User | `uid 10001` in the image, and `user="10001:10001"` on create |
| Privileges | `cap_drop=["ALL"]`, `security_opt=["no-new-privileges"]`, `privileged=False` |
| Filesystem | `read_only=True`, `tmpfs={"/tmp": "size=16m,noexec,nosuid"}`, no mounts |
| Memory | `mem_limit="256m"`, `memswap_limit="256m"`. An OOM kill gives `memory_exceeded`. |
| CPU and processes | `nano_cpus=1_000_000_000`, `pids_limit=64`, ulimits `nofile=64`, `fsize=1 MB` |
| Time | Per case: `timeLimitMs`, enforced by the harness. Per container: the sum of the case limits plus 3 s, capped at 30 s, enforced by the runner service and measured from the container's start. If it stops the container, the first case with no result counts as `timeout` and the rest as not run. |
| Output | User stdout and stderr are captured at 4 KB per case. Writing more than 1 MB (the `fsize` limit) raises `OSError` in the user's code. The results are read up to 512 KB, and Docker keeps at most 4 MB of a container's log |
| Environment and secrets | Empty environment, no Docker socket, no exercise files. The image contains only `supervisor.py` and `harness.py`. |
| Concurrency | At most 2 sandboxes at once. Time spent queueing never counts toward a time limit. A request that waits 30 s for a slot gets a 503 "runner busy", and no attempt is saved. |

**Docker access:** only the `runner` compose service mounts the Docker socket. It runs `runner_service/` from the app's image, on an internal network with no published port, and has two routes: `GET /status` and `POST /run`, which takes a payload and a time limit. The app calls it at `RUNNER_URL` and can't choose any container setting. The service runs as root, which the socket needs, but with no capabilities, a read-only filesystem and no credentials.

**Cleanup:** every container gets its name before it is created, so it is removed even if Docker's answer is lost. It also gets an owner label (the compose project's name), and the service removes its owner's leftovers when it starts. A container whose service has died ends itself after 40 s.

**Runner image:** the start scripts build it (`docker build --tag coding-practice-runner:latest runner/`).

**Availability:** `GET /api/runner/status` asks the runner service, which pings Docker, inspects the image and caches the answer for 10 s. When the runner is unavailable, Run and Submit return 503 and are disabled in the UI, which shows *"Code runner unavailable: \<reason\>. Start Docker and run scripts/start-mac.sh (it builds the runner image)."*

**Verdicts:**
- The possible verdicts are `accepted`, `wrong_answer`, `runtime_error`, `timeout`, `memory_exceeded`, `syntax_error` and `runner_error`.
- The first failing case decides the verdict. Cases that were not run are never counted as passed or failed.
- **Hidden cases** are reported only as `{total, passed, failed, errors, timeouts, notRun, firstFailure}`, where `firstFailure` is the ordinal of the first failing hidden case, or null. No API field can carry their data.

## 6. Database

PostgreSQL 17, SQLAlchemy 2.x and Alembic. `.claude/rules/database.md` is the schema's source of truth and changes in the same commit as each migration.

- **Connection:** `DATABASE_URL` (`postgresql+psycopg://user:password@db:5432/practice`) is built by compose from the `POSTGRES_*` variables.
- **Storage:** the data lives in the named volume `practice_pgdata`.
- **Startup:** `app` waits for the `db` health check, and `entrypoint.sh` runs `alembic upgrade head` before Uvicorn.
- **Sessions:** routes get a `Session` from the request-scoped `DbSession` dependency, which commits after the route and rolls back on error. Repositories take the session as an argument.

| Table | Columns | Constraints and indexes |
|---|---|---|
| `users` | `id` identity; `email varchar(320)`, stored trimmed and lowercase; `password_hash varchar(255)` (Argon2); `created_at` | `uq_users_email` |
| `sessions` | `id`; `user_id`; `token_hash varchar(64)` (SHA-256 of the cookie token); `expires_at`; `created_at` | FK cascade, `ix_sessions_user_id`, `uq_sessions_token_hash` |
| `drafts` | `user_id`; `exercise_slug varchar(100)`; `code text` (at most 20 KB); `updated_at` | PK `(user_id, exercise_slug)`, FK cascade |
| `attempts` | `id`; `user_id`; `exercise_slug`; `kind` (`run`/`submit`); `code`; `verdict`; `passed_count`; `total_count`; `sample_results json`; `hidden_summary jsonb` (null for a run); `duration_ms`; `created_at` | FK cascade. CHECKs on `kind`, `verdict`, `0 <= passed_count <= total_count` and `(kind = 'submit') = (hidden_summary IS NOT NULL)`. `ix_attempts_user_id_exercise_slug_id`, `ix_attempts_user_id_id` |
| `tutor_messages` | `id`; `user_id`; `exercise_slug`; `role` (`user`/`assistant`); `action` (`hint`/`review`/`mock`/`chat`/`solution`); `content`; `created_at` | FK cascade. CHECKs on `role` and `action`. Index on `(user_id, exercise_slug, id)`, which is the conversation order |
| `timed_runs` (Phase 8) | `id`; `user_id`; `exercise_slug`; `time_limit_seconds`; `started_at`; `finished_at` (null until the test ends); `outcome` (`solved`/`not_finished`, null until the test ends) | FK cascade. CHECKs on `outcome`, `time_limit_seconds > 0` and `(finished_at IS NULL) = (outcome IS NULL)`. Index on `(user_id, exercise_slug, id)`. At most one open test per user, by a partial unique index |

All timestamps are `timestamptz` with a server default of `now()`.

**Invariants:**
- Every user-data query filters by the current user, so another user's rows read as 404.
- `exercise_slug` has no FK, because exercises are files. Rows for a removed slug are kept and skipped in lists.
- Status is derived per user, never stored: `solved` (an accepted submit), `attempted`, or `not_started`.
- `attempts` is append-only. Run and Submit save the draft and the attempt in one transaction.
- A Run or Submit keeps a draft that was saved after the request arrived, because that draft is newer than the judged code. Autosave always overwrites.
- `total_count` counts every case sent, including cases not run.
- `sample_results` is `json`, because `jsonb` re-sorts object keys and would lose the arguments' signature order.
- PostgreSQL can't store NUL characters, so they are saved as U+FFFD. Judging uses the original code.
- No column holds hidden-case data.

## 7. API

All JSON is camelCase through a shared `CamelModel`. Unknown `/api/*` paths return a JSON 404, and every other path serves the frontend. Every route except `/api/health` and `/api/auth/*` requires a session, and returns 401 without one.

| Route | Purpose |
|---|---|
| `GET /api/health` | Liveness, including a database ping |
| `GET /api/auth/status` · `POST /api/auth/sign-up` · `POST /api/auth/sign-in` · `POST /api/auth/sign-out` · `GET /api/auth/me` | Accounts (§10) |
| `GET /api/exercises?difficulty=&topic=&pattern=&q=` | The library list, with status |
| `GET /api/exercises/{slug}` | Prompt, examples, constraints, starter, samples, draft and status |
| `PUT /api/exercises/{slug}/draft` | Autosave `{code}` |
| `POST /api/exercises/{slug}/run` · `POST /api/exercises/{slug}/submit` | Judge `{code}`, then save the draft and the attempt |
| `GET /api/attempts?slug=&verdict=&kind=&before=&limit=` · `GET /api/attempts/{id}` | History (§11) |
| `GET /api/progress?tz=` | Progress summary (§11) |
| `GET /api/exercises/{slug}/solution` | The reference solution and its explanation, with the dry runs, as `{code, explanation, dryRuns}`, for the workspace's **Show solution** button (§9). Independent of the tutor. |
| `GET /api/runner/status` · `GET /api/tutor/status` | Availability |
| `GET /api/exercises/{slug}/tutor/messages` · `POST /api/exercises/{slug}/tutor` · `DELETE /api/exercises/{slug}/tutor/messages` | Tutor (§8) |
| `GET /api/course` | The essentials course with the user's progress (§17) |
| `GET /api/timed-run` · `POST /api/exercises/{slug}/timed-run` · `POST /api/timed-run/end` | The open timed test, start one, and end it early (§16) |

**Errors:**
- 404: an unknown slug, or another user's data.
- 503: the runner is unavailable or busy, or the tutor isn't configured.
- 502: the LLM provider failed.
- 422: code over 20 KB or not valid Unicode, or a message over 4000 characters. The body gives the location, message and type of each problem, and never repeats the input.

## 8. AI tutor

**Configuration** (server-side, in `.env`):
- `LLM_BASE_URL`, which must include `/v1`;
- `LLM_MODEL`;
- `LLM_API_KEY`. When it is empty, the tutor is disabled and the rest of the app works normally. `GET /api/tutor/status` returns `{enabled: false}`, and every tutor endpoint returns 503 without calling the provider.

**Tutor button:** the tutor lives behind an **AI tutor** button in the workspace toolbar, next to Run and Submit.
- **Configured:** the button toggles a chat drawer on the right of the workspace, holding the Hint, Review, Mock interview and "Ask AI for a full solution" actions, the conversation and the chat box. The drawer's open or closed state is remembered per browser.
- **Not configured** (`enabled: false`): the button is shown **greyed out**, with the tooltip "AI tutor not configured". It stays clickable (`aria-disabled`, not `disabled`). A click opens a **warning popup**, "AI tutor is not configured. Set `LLM_API_KEY` in `.env` and restart the app.", with an OK button. No drawer opens and no tutor request is sent.
- The frontend reads `GET /api/tutor/status` once per page load, so changing `.env` takes effect after a restart and a reload.

The call is `litellm.completion(model=f"openai/{LLM_MODEL}", api_base=LLM_BASE_URL, api_key=LLM_API_KEY, messages=..., reasoning_effort="low")`, made only through `services.tutor._complete`, which every test stubs.

**Context:** `services/tutor.py` is the only place that builds LLM messages, and it includes only:
- the action's system prompt;
- the problem statement (title, prompt, examples, constraints and signature);
- the current code;
- the sample results of the latest Run or Submit, never its hidden summary;
- the last 30 messages of the conversation.

Hidden cases, the hidden summary and `solution.py` are never included. A sentinel test enforces this.

| Action | Behaviour |
|---|---|
| `hint` | One small next-step hint, at most 3 sentences, with no code. Each further hint builds on the earlier ones. |
| `review` | Reviews reasoning, edge cases (including ones the samples miss), readability, and time and space complexity, plus one concrete improvement. It doesn't rewrite the solution. |
| `mock` | An interviewer who asks one question at a time and waits for the answer before giving feedback. It persists across `chat` turns until the conversation is cleared. |
| `chat` | A follow-up answered under the same no-spoiler rules |
| `solution` | Only from the "Ask AI for a full solution" button, after a confirm step. The tutor writes its own solution, building on the current code. It is the only prompt that allows a full solution, and it is separate from the reference solution (§9). |

If the user asks for the answer in chat, the tutor points them to that button or to **Show solution**.

## 9. Frontend

Static export, so pages take query parameters instead of dynamic routes.

- **`/`, the library:**
  - difficulty, topic and pattern filters, a title search, and a group-by-pattern view with solved counts;
  - an **Interview favourites** switch, which combines with the other filters;
  - a table showing status, title, difficulty and topics, with a small badge on each favourite;
  - filters kept in the URL and remembered by the browser: the page opens with the last ones, unless its link has its own. **Clear filters** shows while one is on. The page loads the whole list once and filters it in the browser; solved counts cover the whole pattern, whatever the filters hide, except that **Interview favourites** limits them to the favourites.
- **`/problem/?slug=`, the workspace:**
  - **Left tabs:** Description (with the attribution line) and Attempts (§11).
  - **Toolbar:** beside the title: Reset, **Show solution**, **Start timed test**, Run, Submit and the **AI tutor** button, which opens the chat drawer (§8).
  - **Show solution:** shows the exercise's reference `solution.py` read-only, after a confirm step, with a **Copy** button. It works without an `LLM_API_KEY`. The exercise's `explanation.md` is shown next to the code (§4).
  - **Right pane:** the CodeMirror editor, and below it a results panel with the verdict banner, expandable sample cases and the hidden summary.
  - **Autosave:** 800 ms after the last edit, one save at a time with the newest winning, flushed on page hide, and a Saved / Saving… / Not saved indicator.
  - **Unavailable states:** a disabled runner disables Run and Submit and shows its setup message. An unconfigured tutor greys out the AI tutor button and shows the warning popup on click (§8).
  - **Keyboard:** `Ctrl/Cmd+Enter` runs and `Ctrl/Cmd+Shift+Enter` submits.
  - **Resizable columns:** handles between the columns (the tutor's too), and between the editor and the results. They work with a mouse, a finger or the arrow keys, and a double click resets them. The browser remembers the sizes, separately with and without the tutor.
- **Narrow screens** (below 1024 px): the workspace shows one part at a time (Problem, Code, Results, Tutor), with Run and Submit fixed at the bottom and the other actions in a **More** menu. Run and Submit move to the results. Below 768 px the header folds into a menu and the tables become cards. The page is the same elements at every width, so a change of width loses no code, undo history or tutor answer.
- **Look:** neutral greys with one violet accent, green, amber and red for results, and a dark mode that follows the system. Every colour is a variable in `globals.css`, the code colours included.
- **`/login/` and `/signup/`:** `/signup/` shows "Sign-up is closed" when it is closed. Any 401 redirects to `/login/`.
- **`/submissions/`:** history across problems (§11).
- **`/course/`:** the essentials course (§17).
- **Header:** Problems, Course, Submissions, the user's email and Sign out.
- **State:** `lib/api.ts` is a typed fetch wrapper. There is no state library: pages use `useState` and `useEffect` with a small `useApi` hook.

## 10. Accounts

| Area | Behaviour |
|---|---|
| Sign-up | `{email, password}`. The email is trimmed, lowercased and shape-checked. The password is 8–128 characters, hashed with Argon2 (`pwdlib`). A duplicate email gives 409. Success gives 201 with `{id, email}` and signs the user in. |
| Sign-up gate | Open only while `users` is empty, unless `ALLOW_SIGNUP=true`. The check runs under `pg_advisory_xact_lock`, so two first sign-ups can't both succeed. A closed sign-up gives 403. `GET /api/auth/status` returns `{signupOpen}`. |
| Sign-in | A wrong password and an unknown email give the same 401, and an unknown email still runs a dummy hash check. 10 failures per email in 15 minutes give 429 with `Retry-After` and a "Try again in N minutes" message, from an in-process sliding window. Successful sign-ins don't count. |
| Session | A `secrets.token_urlsafe(32)` token in the `practice_session` cookie (`httpOnly`, `SameSite=Lax`, 30 days). Only its SHA-256 hash is stored. Signing in or up deletes the user's expired sessions and the browser's previous session. Sign-out deletes the current one, gives 204 and is safe to repeat. `GET /api/auth/me` returns `{id, email}`. |
| CSRF and CORS | Same-origin, `SameSite=Lax` and JSON-only bodies. `CORS_ORIGINS` may not contain `*`. |
| Password reset | `docker compose exec app python -m cli reset-password <email>`, which prompts for the new password and deletes the user's sessions |

## 11. Attempt history

Every Run and Submit is stored. Views show Submits by default, with a way to include Runs.

- **`GET /api/attempts`:** returns `{items, nextBefore}`, newest first and paged by `id`, with `limit` at most 50.
  - Each item is `{id, slug, title, difficulty, kind, verdict, passedCount, totalCount, durationMs, createdAt}`.
  - `GET /api/attempts/{id}` adds `code`, `sampleResults` and `hiddenSummary`.
- **`GET /api/progress?tz=`:** returns `{solvedByDifficulty, totalByDifficulty, submits, streakDays}`. The streak counts consecutive days with an accepted submit, ending today or yesterday, in the browser's IANA time zone. An invalid zone gives 422.
- **Attempts tab:**
  - rows show the verdict, the kind, passed/total, runtime and a relative time;
  - a row opens a read-only detail view with the code, the sample results and the hidden summary;
  - **Load into editor** (after a confirm step) and **Compare with current** (a side-by-side diff);
  - the list refreshes after each Run and Submit.
- **`/submissions/`:**
  - a progress header (solved per difficulty, submits and the streak);
  - problem, verdict and kind filters, kept in the URL and remembered like those of the library. The problem filter lists only the problems you have tried;
  - a table with **Load more**;
  - the same detail view, with **Open in workspace**.

## 12. Exercise library

The target is 198 exercises across 18 pattern categories:

| Source | Count | When |
|---|---|---|
| Imported Exercism function-style exercises (MIT) | 51 | v1 (already imported) |
| Imported Exercism class-based exercises, using script cases | 33 | v2, Phase 11 |
| Original core pattern exercises | 8 | v2, Phase 10 |
| Original pattern exercises | 52 | v3, Phase 12 |
| Original exercises for the missing NeetCode 150 techniques | 42 | v3, Phase 13 |
| Original exercises often asked in interviews | 12 | v3, Phase 17 |

**Exercism import (`scripts/import_exercism.py`):**
- **What it does:** it reads a local clone of `github.com/exercism/python` using only the standard library. It parses the generated unittest files with `ast` and never runs code from the clone.
  - A stub call with literal arguments becomes a case: `assertEqual` and its variants become `expected`, `assertCountEqual` becomes `unordered`, and `assertRaises` becomes `error`.
  - The track's introduction, instructions and Python notes become `prompt.md`, with Exercism-specific fences turned into blockquotes.
  - The stub becomes `starter.py` and `.meta/example.py` becomes `solution.py`.
  - The first 2 tests that expect a value are the samples, unless `scripts/exercism_samples.py` lists others. It does so where the first 2 would leave a function untested.
  - `scripts/exercism_extra_cases.py` adds our own hidden cases, for mistakes that Exercism's tests accept.
  - The track's 1–10 difficulty maps to easy (1–3), medium (4–6) and hard (7–10).
  - Patterns, topics and time-limit overrides come from the `CURATED` and `TIME_LIMITS_MS` tables in the script.
- **Re-runs:** re-running rewrites only the curated slugs.
- **Selection:** interview-relevant, non-deprecated exercises only.
- **Excluded:** trivia and songs; randomness (`robot-name`, `simple-cipher`); floats and operator overloading (`darts`, `space-age`, `rational-numbers`, `complex-numbers`); callbacks (`react`); I/O (`grep`, `paasio`); dates (`meetup`, `gigasecond`); refactoring exercises (`ledger`, `markdown`).
- **Class-based tests (v2, Phase 11):** a straight-line test method becomes a script.
  - Each statement becomes a step. An assertion becomes a step with the checked expression and its `expected` value.
  - `assertIn`, `assertNotIn`, `assertNotEqual` and comparisons with the user's own classes become an expression that must be `true`.
  - `assertRaises` becomes a step with an `error`.
  - Calls to the test class's helper methods are replaced by the helper's body. Three exercises use a simpler version of their helper, from the `HELPERS` table in `scripts/exercism_scripts.py`.
  - Some stubs leave out methods, arguments or error messages that only Exercism's test file shows. `scripts/exercism_fixes.py` completes those starters and adds a "What the tests expect" section to the prompt.

| Phase 11 area | Exercises |
|---|---|
| Linked structures | `linked-list`, `simple-linked-list`, `circular-buffer` |
| Trees | `binary-search-tree`, `zipper`, `pov`, `tree-building` |
| Graphs and grids | `word-search`, `connect`, `go-counting`, `dominoes`, `queen-attack`, `robot-simulator` |
| Design and state | `custom-set`, `clock`, `bank-account`, `grade-school`, `high-scores`, `matrix`, `kindergarten-garden`, `bowling`, `scale-generator`, `allergies`, `rest-api` |
| Validation and parsing | `luhn`, `phone-number`, `sublist`, `yacht`, `proverb`, `pascals-triangle`, `palindrome-products`, `relative-distance`, `save-the-cow` |

**Pattern coverage and original exercises.** The eight core pattern exercises come first, in v2 (Phase 10): `top-k-tags`, `nearest-depots`, `insert-maintenance-window`, `rooms-needed`, `island-survey`, `course-prerequisites`, `longest-unique-session` and `pair-within-budget`. They are plain functions, so they need neither script cases nor support types. The other 52 follow in v3 (Phase 12).

| Pattern | Existing | New | Original exercises |
|---|---|---|---|
| Arrays & hashing | anagram, isogram, pangram, word-count, scrabble-score, tournament, poker, custom-set, high-scores, grade-school | 2 | `running-balance-queries` (prefix sums for the net change between days), `longest-version-streak` (the longest run of consecutive versions, O(n)) |
| Two pointers | pythagorean-triplet | 4 | `ticket-code-palindrome` (allowing one deletion), `pair-within-budget`, `zero-sum-adjustments` (unique triples), `gutter-capacity` (water held between roof heights) |
| Sliding window | series, largest-series-product | 3 | `longest-unique-session`, `skills-covering-shift` (the shortest window covering required counts), `rolling-max-latency` (monotonic deque) |
| Stack | matching-brackets, forth | 3 | `next-warmer-reading` (monotonic stack), `largest-billboard` (the largest rectangle under a histogram), `undoable-editor` (undo and redo, script) |
| Binary search | binary-search, square-root | 4 | `rotated-log-search`, `minimum-truck-capacity` (search on the answer), `sorted-seat-map` (a row- and column-sorted grid), `versioned-config-store` (get at a timestamp, script) |
| Linked lists | linked-list, simple-linked-list, circular-buffer | 5 | `reverse-playlist`, `loop-detector` (cycle start), `drop-nth-from-end`, `merge-sorted-feeds` (k-way merge with a heap), `lru-session-cache` (script) |
| Trees | binary-search-tree, zipper, pov, tree-building, satellite | 7 | `org-chart-levels` (level order), `catalog-order-check`, `kth-cheapest-item`, `common-manager` (LCA), `longest-reporting-chain` (diameter), `best-route-sum` (max path sum), `org-chart-codec` (serialise and parse back) |
| Tries | none | 3 | `autocomplete-index` (top-3 suggestions per prefix, script), `wildcard-dictionary` (`.` wildcards, script), `grid-word-hunt` (trie and DFS) |
| Heaps | none | 5 | `kth-highest-score` (script), `nearest-depots` (k closest points), `cooldown-scheduler`, `streaming-lower-median` (two heaps, script), `top-k-tags` |
| Backtracking | alphametics, killer-sudoku-helper, dominoes | 3 | `budget-combinations` (reusable items hitting a total), `team-seating` (constrained permutations), `n-guards` (non-attacking queens) |
| Graphs | two-bucket, word-search, connect, go-counting | 4 | `island-survey` (count and largest area), `course-prerequisites` (topological order), `spreading-outage` (multi-source BFS), `redundant-cable` (union-find) |
| Advanced graphs | none | 3 | `network-latency` (Dijkstra), `cheapest-wiring` (MST), `budget-flights` (at most k stops, Bellman-Ford) |
| 1-D DP | change, book-store | 4 | `staircase-steps`, `house-heist-planner` (with a circular-street flag), `message-decodings`, `longest-rising-trend` (LIS in O(n log n)) |
| 2-D DP | knapsack | 4 | `grid-routes` (with blocked cells), `shared-subsequence` (LCS), `weighted-edit-cost`, `change-combinations` |
| Greedy | roman-numerals, book-store | 2 | `relay-reachability` (reachable, and the minimum hops), `fuel-loop` (the circular route's starting station) |
| Intervals | none | 3 | `insert-maintenance-window`, `rooms-needed` (sweep line), `cancel-fewest-bookings` |
| Math & geometry | prime-factors, sieve, all-your-base, perfect-numbers, spiral-matrix, game-of-life, affine-cipher and others | 0 | none |
| Bit manipulation | secret-handshake, variable-length-quantity | 1 | `odd-badge-out` (the single unpaired id, in O(1) space) |

A coverage test counts our own exercises per pattern. Each batch raises its numbers, up to the "New" targets. Phases 13 and 17 raise them further.

**Missing NeetCode 150 techniques (v3, Phase 13).** The [reference list](https://github.com/richard7ao/neetcode-150) is used only as a checklist of problem names and techniques. Its descriptions, examples, code and tests are never copied or reworded, because the problems come from LeetCode. Each exercise starts from the technique and gets its own story, signature, solution and tests. `docs/neetcode-coverage.md` matches all 150 names to our exercises, and the app never shows it, because it gives away the approach. The prompt and the starter don't name the technique either.

Eight problems are left out:
- Clone Graph and Copy List with Random Pointer, because the judge compares values and can't tell a copy from the original;
- Plus One, Reverse Integer and Sum of Two Integers, which have little practice value with Python's unlimited integers;
- Subsets, Palindromic Substrings and Number of 1 Bits, which are too close to exercises in the phase.

**Authoring workflow for original exercises:**
1. **Scaffold:** `scripts/new_exercise.py <slug> --pattern <pattern>` creates the folder, including `_authoring/brute.py` and `_authoring/generate.py`. `--class` starts a class-based exercise, and `--support` adds lists or trees.
2. **Write the exercise:**
   - the prompt (story, task, input and output, constraints, and 2 examples);
   - the starter signature;
   - an optimal `solution.py`, with its complexity in a comment;
   - an `explanation.md` with the six sections (§4);
   - an obviously correct `brute.py`;
   - a `generate.py` with edge cases (empty, single item, duplicates, negatives, limits), a seeded random generator, and at least one performance-sized case. For a class, each case is a script whose lines are marked `check` or `raises`, and `build_cases.py` fills in what `solution.py` gives.
3. **Build the cases:** `scripts/build_cases.py <slug>` runs everything in the locked-down container.
   - It cross-checks `solution.py` against `brute.py` on every small case.
   - It checks that `brute.py` times out on every performance case while `solution.py` passes at least 5× under the limit.
   - It checks that `generate.py` returns the same cases twice.
   - It writes `samples.json` and `hidden.json` only if every check passes. `--dry-run` runs every check and writes nothing.
4. **Check in the sandbox:** the sandbox suite accepts `solution.py` and rejects `starter.py`.
5. **Review:** clarity, no ambiguity, constraints that match the tests, and a unique story.

## 13. Environment and configuration

**`.env.example`:**

```dotenv
# AI tutor (optional). Any OpenAI-compatible API; leave LLM_API_KEY empty to run without the tutor.
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-6-luna
LLM_API_KEY=
# OpenRouter: LLM_BASE_URL=https://openrouter.ai/api/v1, LLM_MODEL=openai/gpt-6-luna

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

`DATABASE_URL`, `RUNNER_URL` and `RUNNER_OWNER` are set by compose.

**`.claude/`:**

| File | Content |
|---|---|
| `rules/database.md` | The schema (§6), invariants, and connection and storage details |
| `rules/python-api-conventions.md` | Backend specifics: the module layout, `CamelModel`, the exercise loading path, the test stub boundaries (`services.tutor._complete` and the Docker client factory), and `CurrentUser` |
| `skills/openai/SKILL.md` | LiteLLM calls with the `LLM_*` variables |

## 14. Docker and scripts

- **`Dockerfile`** (build context is the repo root):
  - a Node stage builds `frontend/out`;
  - a uv Python 3.14 stage runs `uv sync --locked --no-dev`, then copies `backend/`, `exercises/` (to `/app/exercises`) and `frontend/out`;
  - it runs as the non-root `app` user, with a `/api/health` health check and `ENTRYPOINT ["./entrypoint.sh"]`.
- **`runner/Dockerfile`:** `python:3.14-slim`, `uid 10001`, the standard library, `supervisor.py` and `harness.py` only, with `ENTRYPOINT ["python", "-I", "-S", "/opt/harness/supervisor.py"]`.
- **`compose.yaml`:**
  - `db`: Postgres 17, with a health check and the `practice_pgdata` volume;
  - `runner`: the runner service (§5), the only one with the Docker socket, on an internal network with no ports;
  - `app`: depends on a healthy `db`, gets `DATABASE_URL`, `RUNNER_URL`, `LLM_*`, `ALLOW_SIGNUP` and `CORS_ORIGINS`, and is published on `127.0.0.1:8002:8000`.
- **Scripts:** `scripts/start-{mac,linux}.sh` (POSIX `sh`, `set -eu`) and `start-windows.ps1` (`$ErrorActionPreference = 'Stop'`, passing on `$LASTEXITCODE`).
  - Start resolves the repo root, fails with a hint if `.env` is missing, builds the runner image, runs `docker compose --project-directory <root> up --build --detach --wait --remove-orphans`, and prints `http://localhost:8002`.
  - Stop runs `docker compose down --remove-orphans` and never passes `--volumes`.
  - `--remove-orphans` clears out containers of services that a newer version has dropped.

## 15. Testing

Backend, run from `backend/`:

```bash
uv run --locked ruff check . && uv run --locked ruff format --check .
uv run --locked mypy
uv run --locked pytest -m "not integration and not sandbox"   # no Docker
uv run --locked pytest -m integration                          # PostgreSQL via testcontainers
uv run --locked pytest -m sandbox                              # Docker + runner image
uv run --locked pytest tests/unit/test_judge.py::test_unordered_compare
```

| Suite | Covers |
|---|---|
| `tests/unit/` | Catalog validation, comparison modes, exception and script judging, verdict precedence, the hidden summary, serialisation and support types, tutor messages (the sentinel leak test), the syntax pre-check, container settings (against a fake Docker client), auth helpers and the limiter, and pattern coverage |
| `tests/api/` | Every route's contract with stubbed services. No hidden data in any response. 503 when unavailable, and 401 without a session. Every OpenAPI property is camelCase. Accounts: the sign-up gate, the same 401 for a wrong password and an unknown email, and 429 with `Retry-After`. |
| `tests/integration/` | Real migrated PostgreSQL: sessions (expiry, revocation, cascade), concurrent first sign-up, drafts, attempts, history paging and filters, status and progress (a streak across time zones), the tutor thread, and per-user isolation. The migration round trip (`upgrade head`, `downgrade base`, `upgrade head`) and a clean `alembic check`. |
| `tests/sandbox/` | The real runner image: every `solution.py` is accepted and every `starter.py` rejected, the samples call every function the user has to write, and Run fails when one is emptied in `solution.py`. Timeouts with cleanup, a memory bomb, a fork bomb, no network, non-root, no secrets in the environment, no socket and no exercise files, a read-only root, output truncation, results that can't be forged on stdout, and script state, mid-script raises and script timeouts. |

**Frontend:** `npm run lint`, `npm run test` (vitest) and `npm run build`.

**E2E** (`e2e/`, Playwright against the compose stack on a fresh volume):
- accounts and the sign-up gate;
- an accepted submit, a wrong answer, a timeout and a syntax error;
- the tutor disabled: with no `LLM_API_KEY`, the AI tutor button is greyed out, a click shows the warning popup and opens no drawer, and Run, Submit and Show solution still work (added with the tutor in v3);
- the runner unavailable;
- history and Load into editor;
- a timed test: solved within the limit, and one that runs over;
- a class-based exercise (added in v2);
- the essentials course: Continue opens the next unsolved problem (added in v3);
- the layout: dragging, remembering and resetting the columns, the phone views and menus, and every page at both sizes in light and dark mode.

The e2e stack keeps sign-up open so that each test has its own user, so the closed sign-up page and the runner-unavailable state are shown by answering their status requests in the browser. The real gate and an unreachable runner are covered by the backend's integration and API tests.

**Exercise page check** (`e2e/exercise-pages.spec.ts`). One test per exercise is generated from the `exercises/` folder. For each one, it:
- opens `/problem/?slug=…`;
- checks that the title, prompt, examples and constraints render, that the editor holds the starter code, that the sample cases render (including scripts, `$list` and `$tree`), and that imported exercises show the attribution line;
- checks that the browser console has no errors;
- pastes in `solution.py`, clicks **Run** and expects every sample to pass;
- saves a tall screenshot to `e2e/screenshots/<slug>.png` (git-ignored) for manual review.

It runs headless with `e2e/run.sh exercise-pages`, or with `--grep <slug>` added for one exercise. `run.sh` starts a throwaway copy of the app (its own compose project, port 8012 and volume) and removes it at the end. It uses no LLM tokens.

**Browser checks by Claude** (Claude in Chrome) are kept to the cases where human-style judgement pays off, because every screenshot costs tokens:
- the first exercise that uses a new rendering feature (the first script case, the first `$list` and `$tree` exercise, the first prompt with tables or blockquotes);
- any exercise the page check flags;
- 1–2 sample exercises per new batch.

Claude reads page text (`get_page_text` or `read_page`) where it can, takes screenshots only to judge layout, and attaches its findings to the PR.

## 16. Timed test mode

Practice without a clock is the default, with the tutor and Show solution available. A timed test is for checking that you can solve an exercise on your own.

- **Starting:** a **Start timed test** button in the workspace asks for a time limit in minutes. You choose it, and the recommended time for the exercise's difficulty is shown next to it: 15 minutes for easy, 25 for medium and 40 for hard. The editor starts from the starter code, after a confirm step if there is a draft.
- **One at a time:** only one test can be open. Other exercises show a link to it, and have no Start button until it ends.
- **During a test:** a countdown is shown, and the AI tutor and Show solution buttons are hidden. A **Get help** button stays available. Run and Submit work as usual. The clock runs from the server's `started_at`, so a reload doesn't reset it. The API gives the time left, so the browser's clock need not be right.
- **Solved:** an accepted Submit within the limit ends the test and records the time. The time of the Submit is when the request arrives, so judging time doesn't count.
- **Not finished:** a test that reaches its limit, or that you end early, is marked **Not finished**.
- **Get help:** after a confirm step, it ends the test as **Not finished**, with no time recorded, and returns you to normal practice with your code kept and the AI tutor and Show solution back.
- **When time runs out:** the test ends and a message offers **Keep going**. It returns you to normal practice with your code kept and the AI tutor and Show solution back. Solving the exercise after that counts as a normal submit, and the test stays **Not finished**.
- **Best time:** the shortest solved test for the exercise, derived from `timed_runs` and never stored. It is shown in the workspace and the library. Tests that were not finished never count.

## 17. Essentials course (v3)

A guided path through the most important exercises, to get the hang of each pattern. It reuses existing exercises and adds none.

- **Content:** about 50 exercises, two to four for each of the 18 patterns. The list is agreed with the owner before the lessons are written.
- **Order:** one chapter per pattern, from basic to advanced patterns, and easy to hard inside each chapter.
- **Lessons:** each chapter starts with one page, written by us: when to use the pattern, how to spot it, a small code template and common mistakes.
- **Course page:** the chapters, progress per chapter and overall, and a **Continue** button for the next unsolved exercise. Nothing is locked.
- **Progress:** comes from the existing solved status (§6) and is never stored, so exercises solved earlier already count.
- **Format:** `exercises/course.json` (chapters of `{pattern, title, exercises}`) and one lesson per chapter in `exercises/_lessons/<pattern>.md`, with the sections When to use it, How to spot it, Template and Common mistakes. `GET /api/course` returns the chapters with each exercise's status and the next unsolved one. Both are validated at startup. Every slug exists, appears once and matches its chapter's pattern, and the difficulty never goes down inside a chapter.

---

# Implementation plan

Each phase is one Jira ticket in project **VCP** (board: VCP board) and one PR: build, test, review the backend diff, open the PR, and update `CLAUDE.md`. Tickets are labelled `v1`, `v2` or `v3`. Phase 12's setup and batches are subtasks of VCP-11.

**Build order** (the phase numbers and version labels stay as they are): after Phase 5, all the exercises come first, then the remaining features, then the final checks.

1. Phase 11 · VCP-8: class-based exercises
2. Phase 12 · VCP-11: original pattern exercises
3. Phase 13 · VCP-22: missing NeetCode 150 techniques
4. Phase 17 · VCP-26: 12 more exercises often asked in interviews
5. Phase 18 · VCP-27: the Interview favourites filter
6. Phase 7 · VCP-7: attempt history, which then handles every kind of result from the start
7. Phase 8 · VCP-21: timed test mode
8. Phase 14 · VCP-23: solution explanations
9. Phase 15 · VCP-24: essentials course
10. Phase 16 · VCP-6: AI tutor
11. Phase 9 · VCP-10: final checks and documentation, over the finished app

## v1: the complete app with 51 exercises

### Phase 0: Project setup · VCP-1
- [x] Create the Jira project (VCP) with a Kanban board, and one ticket per phase (VCP-1 to VCP-11, VCP-19 to VCP-27, with the Phase 12 subtasks VCP-12 to VCP-18; VCP-9 is closed).
- [x] Create the git repository, `.gitignore` and the GitHub repository.
- [x] Add `.gitattributes` (`* text=auto`, `*.sh text eol=lf`) and `.dockerignore`.
- [x] Add `.env.example` and a local `.env` (§13).
- [x] Add `.claude/rules/database.md`, `.claude/rules/python-api-conventions.md` and `.claude/skills/openai/SKILL.md` (§13).
- [x] Import 51 Exercism exercises and verify every reference solution in a locked-down container (§12).

### Phase 1: Foundation · VCP-2
- [x] `backend/`: a uv project on Python 3.14.
  - Dependencies: `fastapi`, `uvicorn`, `sqlalchemy`, `alembic`, `psycopg[binary]`, `pydantic`, `litellm`, `docker`, `pwdlib[argon2]`.
  - Dev dependencies: `pytest`, `httpx2`, `ruff`, `mypy`, `testcontainers[postgres]`.
  - Configure ruff, mypy and pytest, with the `integration` and `sandbox` markers.
- [x] `main.py` `create_app()`: the `/api` router, JSON 404s, and the static frontend mounted at `/`.
- [x] `exceptions.py`, `services/models.py` (`CamelModel`) and `api/schemas.py`.
- [x] `repositories/database.py`, the `DbSession` dependency, and a `Base` with a naming convention.
- [x] Set up Alembic `env.py` (`DATABASE_URL`, `compare_type=True`). Write the first migration with all five tables (§6), and review it by hand.
- [x] `GET /api/health` with a database ping.
- [x] `frontend/`: Next.js static export, the base layout, a placeholder library page, `lib/api.ts`, vitest and eslint.
- [x] `Dockerfile`, `entrypoint.sh`, and `compose.yaml` with `db` and `app`.
- [x] Start and stop scripts for mac, linux and windows.
- [x] Tests: health, the JSON 404, the camelCase OpenAPI test, and the migration round trip with `alembic check`.
- [x] Verify: the stack starts healthy, `http://localhost:8002` serves the shell, data survives a restart, and the stop script works.

### Phase 2: Accounts (§10) · VCP-3
- [x] `services/auth.py`: email normalisation, password rules, Argon2 hashing, the dummy verify, and session creation and revocation.
- [x] The sign-up gate under `pg_advisory_xact_lock` (403 when closed, 409 for a duplicate).
- [x] `services/rate_limit.py`: the failed sign-in limiter on `app.state`.
- [x] `repositories/user.py` and `repositories/session.py`.
- [x] `api/auth.py` and the `practice_session` cookie.
- [x] The `CurrentUser` dependency on every router except health and auth, plus a `signed_in` test fixture.
- [x] `cli.py reset-password`.
- [x] Add `ALLOW_SIGNUP` to compose.
- [x] Frontend: `/login/`, `/signup/`, `useSession`, the 401 redirect and the header.
- [x] Tests: unit, API, integration (expiry, revocation, cascade, concurrent first sign-up) and vitest.
- [x] Verify on a fresh volume: sign up, reload, sign out, see sign-up closed, sign in, and run the reset command.

### Phase 3: Run and Submit backend, `binary-search` end to end through the API · VCP-4
- [x] **Prototype first:** through `docker-proxy`, create a locked-down container, send a payload on stdin, read the result from its stdout, and remove it. This is the riskiest unknown, so settle it before building on it, and record the outcome in `CLAUDE.md`.
- [x] Add the `docker-proxy` service and `DOCKER_HOST`. The start scripts build the runner image.
- [x] Rename `functions` to `exports` in `scripts/import_exercism.py` and re-import, so the v1 files already use the final format.
- [x] `services/catalog.py`: load and validate every exercise at startup, including the imported ones, and keep the catalog on `app.state`.
- [x] `GET /api/exercises` (filters, search, status), `GET /api/exercises/{slug}` and `GET /api/exercises/{slug}/solution`.
- [x] `runner/Dockerfile` and `harness.py`: value and exception cases, positional args, the per-case timer, stopping after the first timeout, per-case stdout capture, and results on fd 3 mapped to the container's stdout (§5).
- [x] `services/sandbox.py`: create, write stdin, wait with a wall clock that starts with the container, read, and remove in `finally`. **Every container setting in §5 applies from the first run.**
- [x] `services/judge.py`: the syntax pre-check, comparison modes, exception cases, verdicts, cases not run, and the hidden summary.
- [x] Run, Submit and draft endpoints (draft and attempt in one transaction), plus a basic `GET /api/attempts?slug=` and `GET /api/attempts/{id}`.
- [x] `GET /api/runner/status`, with 503 when the runner is unavailable.
- [x] Tests: unit, API (including hidden-data leaks and 503), integration, and sandbox (every solution accepted and every starter rejected, an infinite loop that ends after one case limit, every container setting, non-root, no network).
- [x] Verify through the API: `binary-search`'s starter fails, and its solution is accepted, including the `ValueError` cases.

### Phase 4: Library and workspace UI · VCP-19
- [x] The library (filters, search, status), with a `pattern` on all 51 exercises so that the pattern filter and grouped view work.
- [x] The workspace: prompt, editor, Run and Submit, results (including cases not run), autosave, the runner-unavailable state, and a basic Attempts tab.
- [x] The **Show solution** button with its confirm step (§9).
- [x] Show output printed at the top level of the code with the first sample (§5).
- [x] Report every case after a load failure as not run (§5).
- [x] Set up Playwright in `e2e/` (config, a sign-in fixture, and `e2e/screenshots/` git-ignored), plus the exercise page check (§15). It passes for every exercise.
- [x] Tests: vitest for the library, the workspace and Show solution.
- [x] Verify in the browser: the starter fails, the solution is accepted, and after a reload the draft is kept and the problem shows as solved.

### Phase 5: Sandbox hardening · VCP-5
The container settings themselves ship in Phase 3. This phase attacks them and adds the remaining limits.
- [x] Abuse tests: a memory bomb, a fork bomb, network access, writes to the root filesystem, and secrets in the environment.
- [x] Output caps. Malformed or oversized output gives `runner_error`.
- [x] Prove that output on stdout and stderr can't forge results, and that user code can't write results for other cases (it runs in its own process, watched by a supervisor).
- [x] The concurrency limit of 2. Queue time never counts toward a time limit, and a 30 s wait gives 503 "runner busy".
- [x] Container cleanup on every path, checked by the runner label, including containers orphaned by an app crash.
- [x] A container log size limit, and a send timeout on the attached stdin socket.
- [x] Bound the memory of the in-app syntax check (nested `try/finally` grows exponentially in `compile`), and create the Docker client without holding the sandbox lock.
- [x] OOM kill → `memory_exceeded`; wall-clock kill → `timeout`.
- [x] Replace the Docker proxy with a runner service that has two routes, and confirm the app has no socket mounted.
- [x] Complete the sandbox suite (§15).

### Phase 7: Attempt history (§11) · VCP-7
- [x] Complete `GET /api/attempts` (filters and paging) and `GET /api/attempts/{id}`.
- [x] `GET /api/progress?tz=`.
- [x] `AttemptDetail`: read-only code, the results, the hidden summary, Load into editor and Compare with current.
- [x] Attempts tab: badges, relative times, the **Include runs** toggle, and a refresh after each Run and Submit.
- [x] `/submissions/`: the progress header, filters in the URL, the table, Load more and Open in workspace.
- [x] Tests: API (filters, paging, 404 isolation, no hidden data), integration (the streak across time zones) and vitest.

### Phase 8: Timed test mode (§16) · VCP-21
- [x] The `timed_runs` table, its migration and repository, with `.claude/rules/database.md` updated in the same commit.
- [x] The endpoints to read, start and end a timed test. An accepted Submit within the limit ends the open test as solved.
- [x] The best time in the exercise and library responses.
- [x] Frontend: Start timed test with the time limit and the recommended time, the countdown, no Show solution during a test, the result, Get help, Keep going when time runs out, and the best time.
- [x] Tests: unit, API, integration (best time, over-time tests, one open test, per-user isolation) and vitest (the hidden buttons, the countdown after a reload, Get help, Keep going).

### Phase 9: End-to-end verification and documentation · VCP-10
- [x] Playwright scenarios (§15), and the exercise page check across every exercise.
- [x] The full check suite passes: backend, frontend and e2e.
- [x] A minimal `README.md` covering:
  - prerequisites, `.env` setup, the start and stop scripts, and the URL;
  - the first account and `ALLOW_SIGNUP`, and the password reset command;
  - adding an exercise.

## v2: core pattern and class-based exercises

### Phase 10: Core pattern exercises (§12) · VCP-20
Moved ahead of Phase 5, because v1 had no heap or interval exercises.
- [x] Add the new topics.
- [x] `scripts/new_exercise.py` and `scripts/build_cases.py`, with a `build_cases.py` dry-run test.
- [x] Add the authoring workflow to the README.
- [x] Heaps: `top-k-tags`, `nearest-depots`
- [x] Intervals: `insert-maintenance-window`, `rooms-needed`
- [x] Graphs: `island-survey`, `course-prerequisites`
- [x] Sliding window and two pointers: `longest-unique-session`, `pair-within-budget`
- [x] Every exercise sets `pattern` and passes `build_cases.py`, the sandbox suite and the exercise page check. Claude browser-checks 1–2 of them (§15).

### Phase 11: Class-based exercises (§4, §12) · VCP-8
- [x] Catalog: the value, exception and script case union, and a startup check of every script line (§4).
- [x] Harness: run script lines and report each step.
- [x] Judge: per-step checks, expected and unexpected raises, and the first failing step.
- [x] Frontend: render scripts as Python and highlight the failing step.
- [x] Importer: script conversion, the extra assertions, and the Phase 11 exercise list.
- [x] Re-import, then run the sandbox suite and the exercise page check on every exercise.
- [x] Run the exercise page check in CI on every PR that touches `exercises/`, `runner/`, `backend/` or `frontend/` (moved here from Phase 9, to cover the exercises still to come).
- [x] Claude browser check of the first script-case exercise, and of any exercise the page check flags (§15).
- [x] Tests: script validation, judge steps, state across steps, a mid-script raise, a script timeout, and tampering with the serialiser.

### Exercise tests cover every function (§4, §12) · VCP-25
- [x] Samples that reach every function the user has to write (`scripts/exercism_samples.py`).
- [x] Our own hidden cases for mistakes that Exercism's tests accept (`scripts/exercism_extra_cases.py`).
- [x] A sandbox test that the samples call each function, and that Run fails when it is empty. It covers new exercises too.

## v3: original pattern exercises

### Phase 12: Original pattern exercises (§12) · VCP-11

**Setup · VCP-12**
- [x] Make the `pattern` field required for every exercise, and add the coverage test.
- [x] `exercises/_support/linked_list.py` and `tree.py`, loaded by the harness and validated by the catalog.
- [x] Render `$list` and `$tree` values in the UI.
- [x] Tests: support builders and serialisers (including cycles), the `_` folder skip, and support types end to end in the sandbox.
- [x] Extend the authoring scripts and the README workflow to script cases and support types.

**Batches.** Each batch is one PR. Every exercise passes `build_cases.py`, the sandbox suite and the exercise page check. Claude browser-checks 1–2 exercises per batch, plus the first `$list` and `$tree` exercises and anything the page check flags (§15).
- [x] **A. Arrays, two pointers, sliding window (7) · VCP-13:** `running-balance-queries`, `longest-version-streak`, `ticket-code-palindrome`, `zero-sum-adjustments`, `gutter-capacity`, `skills-covering-shift`, `rolling-max-latency`
- [x] **B. Stack, binary search, bits (8) · VCP-14:** `next-warmer-reading`, `largest-billboard`, `undoable-editor`, `rotated-log-search`, `minimum-truck-capacity`, `sorted-seat-map`, `versioned-config-store`, `odd-badge-out`
- [x] **C. Linked lists, heaps (8) · VCP-15:** `reverse-playlist`, `loop-detector`, `drop-nth-from-end`, `merge-sorted-feeds`, `lru-session-cache`, `kth-highest-score`, `cooldown-scheduler`, `streaming-lower-median`
- [x] **D. Trees, tries (10) · VCP-16:** `org-chart-levels`, `catalog-order-check`, `kth-cheapest-item`, `common-manager`, `longest-reporting-chain`, `best-route-sum`, `org-chart-codec`, `autocomplete-index`, `wildcard-dictionary`, `grid-word-hunt`
- [x] **E. Backtracking, graphs (8) · VCP-17:** `budget-combinations`, `team-seating`, `n-guards`, `spreading-outage`, `redundant-cable`, `network-latency`, `cheapest-wiring`, `budget-flights`
- [x] **F. DP, greedy, intervals (11) · VCP-18:** `staircase-steps`, `house-heist-planner`, `message-decodings`, `longest-rising-trend`, `grid-routes`, `shared-subsequence`, `weighted-edit-cost`, `change-combinations`, `relay-reachability`, `fuel-loop`, `cancel-fewest-bookings`
- [x] The coverage test passes for all 18 patterns.

### Phase 13: Missing NeetCode 150 techniques (§12) · VCP-22
Needs the authoring scripts (Phase 10), script cases (Phase 11) and the list and tree types (Phase 12). Each group is one PR, and every exercise passes `build_cases.py`, the sandbox suite and the exercise page check. The ticket matches each slug to its NeetCode problem.
- [x] **A. Arrays, sliding window, greedy (10):** `gift-card-pair`, `output-without-one`, `shift-grid-check`, `best-single-trade`, `longest-uniform-run`, `most-profitable-stretch`, `split-delivery-log`, `consecutive-crews`, `blend-to-spec`, `wildcard-brackets`
- [x] **B. Stack, binary search, backtracking, intervals (8):** `lowest-price-stack`, `convoy-count`, `nested-box-layouts`, `merged-median`, `distinct-toppings`, `one-use-vouchers`, `mirror-segments`, `tightest-booking-slot`
- [x] **C. Linked lists, trees (6):** `weave-playlist`, `reverse-in-batches`, `digit-chain-sum`, `matching-org-charts`, `find-team-structure`, `mirror-floor-plan`
- [x] **D. Graphs (4):** `two-basin-runoff`, `infer-sort-order`, `use-every-ticket`, `lowest-flood-crossing`
- [x] **E. DP (7):** `split-hashtag`, `longest-mirror-text`, `strongest-multiplier-run`, `demolition-order`, `longest-climb`, `mini-pattern-matcher`, `trading-with-rest-days`
- [x] **F. Math, bits (7):** `fast-growth-factor`, `long-multiplication`, `outage-grid`, `square-plot-counter`, `active-flags-table`, `missing-ticket-number`, `reversed-signal`
- [x] `docs/neetcode-coverage.md`, and higher per-pattern targets in the coverage test.

### Phase 14: Solution explanations · VCP-23
Comes once every exercise is written. Batches by pattern, one PR each.
- [x] An `explanation.md` in every exercise folder, loaded and validated by the catalog: the idea in plain words, the steps of the code, why it is correct, time and space complexity, edge cases and easy mistakes, and other approaches with their trade-offs. All written by us, for the imported exercises too.
- [x] Return it from `GET /api/exercises/{slug}/solution` and show it in the solution view only, after its confirm step, because it gives the approach away. It is never sent to the AI tutor.
- [x] Tests: every exercise has one, and the exercise page check covers it.

### Phase 15: Essentials course (§17) · VCP-24
Comes after the solution explanations.
- [x] Propose the list of about 50 exercises, and agree it with the owner.
- [x] The course file, its validation at startup and the endpoint.
- [x] The 18 lessons.
- [x] Frontend: the course page with progress and Continue, the lessons, and a link in the header.
- [x] Tests: unit (validation), API, vitest, and a Playwright scenario for Continue.

### Phase 16: AI tutor (§8) · VCP-6
The last feature (it was Phase 6), so that it handles every kind of exercise from the start.
- [x] `services/tutor.py`: settings, `_complete`, the context builder and the per-action prompts.
- [x] Tutor messages repository and endpoints, plus `GET /api/tutor/status` (503 or 502).
- [x] The `solution` action and the "Ask AI for a full solution" confirm flow.
- [x] Frontend: the **AI tutor** toolbar button and chat drawer (actions, the conversation in Markdown, chat, New conversation, a pending indicator). When `enabled` is false, the button is greyed out (`aria-disabled`, with a tooltip) and a click shows the "not configured" warning popup instead of opening the drawer.
- [x] Tests: the sentinel leak test, the sample-results-only context, mock mode persistence, every tutor endpoint returning 503 without a provider call when the key is empty, and vitest for the button (greyed out, popup on click, no drawer and no request when disabled; drawer toggles when enabled).
- [x] Smoke test with a real key: a hint gives no code, a review covers complexity, and the mock interview asks one question at a time.
- [x] Show scripts, `$list` and `$tree` values as the UI does, and extend the sentinel test to scripts.
- [x] Timed tests: hide the AI tutor button during a test, and bring it back after Get help or Keep going.
- [x] The tutor-disabled e2e scenario (§15), and the README section on enabling the tutor.

### Phase 17: Exercises often asked in interviews · VCP-26
Comes before Phase 7. Third-party lists of often-asked problems name some that the library had nothing close to, or only a loose match for. As in Phase 13, only the technique is used: the story, signature, code and tests are ours. One PR, and every exercise passes `build_cases.py`, the sandbox suite and the exercise page check.
- [x] Nothing close (9): `shared-folder` (Longest Common Prefix), `queue-late-arrivals` (Merge Sorted Array), `lift-trip-stretches` (Subarray Sum Equals K), `tidy-formula` (Minimum Remove to Make Valid Parentheses), `lantern-columns` (Binary Tree Vertical Order Traversal), `raffle-draw` (Random Pick with Weight; the random number is an argument, so there is one correct answer), `taste-match` (Dot Product of Two Sparse Vectors), `delegated-hours` (Nested List Weight Sum), `landing-pad-site` (Maximal Square)
- [x] Too loose a match before (3): `same-mix-drinks` (Group Anagrams), `join-recordings` (Merge Intervals), `rename-steps` (Word Ladder)
- [x] Higher per-pattern targets in the coverage test, and the better matches in `docs/neetcode-coverage.md`.

### Phase 18: Interview favourites filter · VCP-27
Comes after Phase 17.
- [x] Mark 48 exercises as interview favourites in `exercises/favourites.json` (§4): 36 existing ones that match the lists, and the 12 new ones. The mark is separate from the pattern, and the catalog checks it at startup.
- [x] Frontend: a switch that shows only the favourites, combines with the other filters and is kept in the URL, and a small badge in the list.
- [x] Tests: unit, API, vitest and a Playwright scenario.

### Dry runs of the samples (asked for in conversation, no ticket)
- [x] The format, its check at startup, the builder and the drawings in the solution view (§4).
- [x] Three examples: `output-without-one` (a list), `island-survey` (a grid) and `org-chart-levels` (a tree).
- [x] Two pointers and sliding window (15).
- [x] Arrays and hashing (36).
- [x] Stack, binary search and bits (23).
- [x] Linked lists, heaps and intervals (21).
- [x] Trees and tries (19).
- [x] Backtracking and graphs (26).
- [x] Dynamic programming and greedy (28).
- [x] Math and geometry (27).
- [x] Make `dry_run.json` required, and test that no exercise lacks one.

### Later
- [ ] Per-exercise notes and a spaced-repetition review queue.
- [ ] More comparison modes (float tolerance, and a custom checker that runs outside the sandbox).
- [ ] Multi-user hardening: email verification and reset, per-user limits, secure cookies behind HTTPS, and stronger runner isolation.
