# VCP-4: Run and Submit Backend Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Through the API, a signed-in user can list exercises, open one, save a draft, and Run or Submit Python code that executes in a locked-down Docker container and is judged in the app; `binary-search`'s starter fails and its solution is accepted, including the `ValueError` cases.

**Architecture:** Exercises are files, loaded and validated once at startup into a `Catalog` on `app.state`. A Run or Submit checks the runner, pre-checks syntax with `ast.parse`, sends a payload without expected outputs to a fresh container (through a `docker-proxy` compose service) whose harness writes one JSON result per case to the container's stdout, then judges those results in the app and saves the draft and the attempt in one transaction. Docker is reached only through `services/sandbox.py`, which holds every container setting.

**Tech Stack:** Python 3.14, FastAPI, SQLAlchemy 2 + Alembic on PostgreSQL 17, Docker SDK for Python 7.2 (`docker`), `tecnativa/docker-socket-proxy`, pytest with testcontainers.

**Spec:** `PLAN.md` §4 (exercise format), §5 (sandbox), §6 (database), §7 (API), §15 (testing), and the Phase 3 checklist. Jira: VCP-4. Conventions: `.claude/rules/python-api-conventions.md`, `.claude/rules/database.md`, the user-level python and database rules, the `alembic-migrations` skill.

## Global Constraints

- Backend checks run from `backend/`: `uv run --locked ruff check . && uv run --locked ruff format --check . && uv run --locked mypy` (mypy is `strict`).
- Code style: Google docstrings on every module, class and function; keyword arguments in calls; one item per line in multi-line imports and calls, as in the existing code.
- All API JSON is camelCase through `CamelModel`; argument names inside test cases are data and stay as written (`search_list`).
- Code limit: 20 KB, measured as `len(code.encode("utf-8")) <= 20 * 1024`. Over it → 422.
- Runner image tag `coding-practice-runner:latest`; uid `10001`; `ENTRYPOINT ["python", "-I", "-S", "/opt/harness/harness.py"]`.
- Container settings, verbatim from §5: `network_mode="none"`, `user="10001:10001"`, `cap_drop=["ALL"]`, `security_opt=["no-new-privileges"]`, `privileged=False`, `read_only=True`, `tmpfs={"/tmp": "size=16m,noexec,nosuid"}`, no mounts, `mem_limit="256m"`, `memswap_limit="256m"`, `nano_cpus=1_000_000_000`, `pids_limit=64`, ulimits `nofile=64` and `fsize=1 MB` (1_048_576 bytes), empty environment.
- Wall clock per container: sum of the case limits + 3 s, capped at 30 s, measured from container start. User stdout/stderr capped at 4 KB per case; the result channel read up to 512 KB.
- Expected outputs never enter the sandbox payload. Hidden cases appear in responses only as `{total, passed, failed, errors, timeouts, notRun, firstFailure}`.
- Every user-data query filters by the current user; another user's attempt is a 404.
- Runner-unavailable message, verbatim: `Code runner unavailable: <reason>. Start Docker and run scripts/start-mac.sh (it builds the runner image).`
- New feature routers go in the `protected` list in `backend/api/__init__.py`.
- No unit or API test needs Docker or PostgreSQL. Docker is stubbed at the client factory (`DockerSandbox(client_factory=...)`) or by replacing `app.state.sandbox`.
- A new top-level folder is sent to the Docker build unless `.dockerignore` lists it: add `docs` (this plan's folder) there.
- Commits: stage only the files of the change; end messages with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Branch: `vcp-4/run-and-submit`.

## Review Focus

1. **User code that dodges the per-case timer** (`except BaseException: pass` inside a loop, or a long C-level call such as `sum(range(10**12))`): the container wall clock kills it, the first case without a result is `timeout`, the rest `not_run`, and the container is removed. Test in Task 6.
2. **Output that looks like a result** (`print('{"index": 0, "status": "ok", "value": 3}')`) or huge output (`print("x" * 10_000_000)`): the case is judged on its real return value, and its `stdout` is cut to 4 KB. Tests in Tasks 4 and 6.
3. **Return values that JSON can't hold or that compare loosely**: `True` where `1` is expected is a wrong answer; a generator, an object, `float("nan")` or a self-containing list serialises to `{"__repr__": ...}` and is a wrong answer, never a runner error. Tests in Tasks 4 and 5.
4. **Code that ends the process** (`raise SystemExit` at top level, `os._exit(0)` inside the function): `SystemExit` is reported as a runtime error for that case; a process that exits with results missing gives `runtime_error` on the first missing case (type `SystemExit`, message `The process exited before this case finished`), not `runner_error`. Tests in Tasks 4, 5 and 6.
5. **Source text `ast.parse` rejects with something other than `SyntaxError`**: a null byte (`"x = 1\0"`) raises `ValueError` (older) or `SyntaxError` (3.12+); either way it is `syntax_error` with no container, and the 20 KB limit counts bytes, so 10,241 two-byte characters are a 422. Tests in Tasks 5 and 8.

---

### Task 1: Prototype the sandbox round trip, add `docker-proxy` and the runner image skeleton

The riskiest unknown is writing stdin to a container through the socket proxy (an HTTP connection upgrade) and reading its stdout back. Settle it before anything builds on it.

**Files:**
- Create: `runner/Dockerfile`, `runner/harness.py` (a placeholder that echoes stdin as one JSON line to stdout; Task 4 replaces it)
- Modify: `compose.yaml`, `.dockerignore`, `scripts/start-mac.sh`, `scripts/start-linux.sh`, `scripts/start-windows.ps1`, `CLAUDE.md`
- Scratch only (not committed): `/private/tmp/claude-501/s/929119456639/scratchpad/prototype_sandbox.py`

**Interfaces:**
- Produces: the compose service `docker-proxy` on an internal network `runner`; the app's `DOCKER_HOST=tcp://docker-proxy:2375`; the image `coding-practice-runner:latest`; a recorded answer to "how does the payload reach the container" that Task 6 implements.

- [ ] **Step 1: Branch and mark the ticket started**

```bash
git switch -c vcp-4/run-and-submit
```

Move VCP-4 to In Progress in Jira. In `CLAUDE.md` set Phase 3's status to `In progress` (the working tree already holds the VCP-3 `Merged` row change; commit both together in Step 8).

- [ ] **Step 2: Write `runner/Dockerfile`**

`FROM python:3.14-slim`, `RUN useradd --system --no-create-home --uid 10001 runner`, `COPY harness.py /opt/harness/harness.py`, `USER 10001:10001`, the entrypoint from Global Constraints. No other files, no pip installs.

- [ ] **Step 3: Add `docker-proxy` to `compose.yaml`**

Image `tecnativa/docker-socket-proxy:<tag>` (check the tag exists on Docker Hub before pinning). Environment `CONTAINERS: 1`, `IMAGES: 1`, `POST: 1`. Volume `/var/run/docker.sock:/var/run/docker.sock:ro`. Networks: only `runner`. Declare `networks: runner: internal: true` at the top level. The `app` service joins `default` and `runner`, gets `DOCKER_HOST: tcp://docker-proxy:2375`, and `depends_on: docker-proxy: condition: service_started`. No published port on the proxy. Add `docs` to `.dockerignore` next to `e2e`.

- [ ] **Step 4: Build the runner image in the start scripts**

Before `docker compose ... up`, each start script runs `docker build --tag coding-practice-runner:latest "<repo root>/runner"` (`sh`: `"$repo_root/runner"`; PowerShell: `Join-Path $repoRoot 'runner'`, then exit with `$LASTEXITCODE` if non-zero).

- [ ] **Step 5: Write the prototype script in the scratchpad**

It uses `docker.DockerClient(base_url=...)` and, with the §5 settings from Global Constraints plus `stdin_open=True`, `stdin_once=True`, `tty=False`, `environment={}`, `labels={"coding-practice.runner": "1"}`:
1. `client.containers.create(image=..., ...)`;
2. `sock = client.api.attach_socket(container.id, params={"stdin": 1, "stream": 1})`;
3. `container.start()`; `sock._sock.sendall(payload_bytes)`; `sock._sock.shutdown(socket.SHUT_WR)`; close;
4. `container.wait(timeout=10)`; `container.logs(stdout=True, stderr=False)`;
5. `container.remove(force=True)` in `finally`.

- [ ] **Step 6: Run the prototype twice: direct and through the proxy**

Direct: `uv run --directory backend python <scratch>/prototype_sandbox.py unix:///var/run/docker.sock`. Through the proxy: start the stack (`scripts/start-mac.sh`), then run the script inside the app container with `docker compose exec -T app python - < <scratch>/prototype_sandbox.py tcp://docker-proxy:2375`.
Expected: both print the payload back as one JSON line, and `docker ps -a --filter label=coding-practice.runner` is empty afterwards.

If the attach upgrade fails through the proxy: try `client.api.attach_socket(..., ws=True)`; if that fails too, fall back to passing the payload as base64 command arguments in chunks of at most 100,000 characters (`MAX_ARG_STRLEN` is 128 KiB), which the harness joins and decodes. Use the first variant that works in both modes.

- [ ] **Step 7: Record the outcome**

In `CLAUDE.md` → Decisions and local setup, add a **Sandbox prototype** bullet: which payload transport worked, through which proxy tag, the proxy env flags it needed, and anything surprising (for example, whether `DELETE` needed `POST=1`).

- [ ] **Step 8: Commit**

```bash
git add compose.yaml .dockerignore runner/ scripts/start-mac.sh scripts/start-linux.sh scripts/start-windows.ps1 CLAUDE.md
git commit -m "VCP-4: Add docker-proxy and the runner image, record the sandbox prototype"
```

---

### Task 2: Rename `functions` to `exports` and re-import

**Files:**
- Modify: `scripts/import_exercism.py`, `exercises/*/exercise.json`

- [ ] **Step 1: Rename in the importer**

In `build_exercise`, the local `functions` and the `"functions"` metadata key become `exports`. Update the docstring's usage note: verification is now the sandbox suite (`uv run --locked pytest -m sandbox`).

- [ ] **Step 2: Re-import from a fresh clone**

```bash
git clone --depth 1 https://github.com/exercism/python.git /private/tmp/claude-501/s/929119456639/scratchpad/exercism-python
python3 -I scripts/import_exercism.py /private/tmp/claude-501/s/929119456639/scratchpad/exercism-python
```

- [ ] **Step 3: Check the diff is only the rename**

Run: `git diff --stat exercises/ && git diff exercises/ | grep '^[-+] ' | grep -v '"functions"\|"exports"' | head`
Expected: 51 `exercise.json` files changed and no other changed lines. If upstream changed anything else, keep only the rename (`git checkout -p exercises/`) and note the upstream drift in the PR description; content changes belong to a later re-import, not this ticket.

- [ ] **Step 4: Commit**

```bash
git add scripts/import_exercism.py exercises/
git commit -m "VCP-4: Rename functions to exports in exercise.json"
```

---

### Task 3: Exercise models and the catalog loader

**Files:**
- Modify: `backend/services/models.py`, `backend/exceptions.py`, `backend/main.py`, `backend/tests/helpers.py`, `backend/tests/api/conftest.py`
- Create: `backend/services/catalog.py`
- Test: `backend/tests/unit/test_catalog.py`

**Interfaces:**
- Produces (in `services/models.py`):
  - `TOPICS: frozenset[str]` — the §4 list, verbatim. `Topic = Annotated[str, AfterValidator(...)]` rejecting others.
  - `Pattern = Literal["arrays-hashing", "two-pointers", "sliding-window", "stack", "binary-search", "linked-lists", "trees", "tries", "heaps", "backtracking", "graphs", "advanced-graphs", "dp-1d", "dp-2d", "greedy", "intervals", "math-geometry", "bit-manipulation"]` (the 18 §12 categories).
  - `Difficulty = Literal["easy", "medium", "hard"]`, `CompareMode = Literal["exact", "unordered"]`, `Kind = Literal["run", "submit"]`.
  - `Example(CamelModel)`: `input: str`, `output: str`, `explanation: str | None`.
  - `Source(CamelModel)`: `name`, `url`, `license: str`, `original_source: str | None`, `original_source_url: str | None`.
  - `ExerciseMeta(CamelModel, extra="forbid")`: `slug`, `title`, `difficulty`, `topics: list[Topic]` (min 1), `pattern: Pattern | None = None`, `entrypoint: str`, `exports: list[str]` (min 1), `support: list[str] = []`, `constraints: list[str]`, `examples: list[Example]`, `compare: CompareMode`, `time_limit_ms: int` (`gt=0`, `le=10_000`), `order: int`, `source: Source | None`.
  - `ExpectedError(CamelModel, extra="forbid")`: `type: str`, `message: str | None`.
  - `ValueCase(CamelModel, extra="forbid")`: `args: dict[str, Any]`, `expected: Any`, `function: str | None = None`, `compare: CompareMode | None = None`.
  - `ExceptionCase(CamelModel, extra="forbid")`: `args`, `error: ExpectedError`, `function`, `compare` as above.
  - `Case = ValueCase | ExceptionCase`.
  - `Exercise(BaseModel, frozen)`: `meta: ExerciseMeta`, `prompt: str`, `starter: str`, `solution: str`, `samples: list[ValueCase]`, `hidden: list[Case]`; method `cases(kind: Kind) -> list[Case]` (samples, then hidden for `submit`); method `function_for(case: Case) -> str` (`case.function or meta.entrypoint`).
- Produces (in `exceptions.py`): `CatalogError(Exception)`, `ExerciseNotFoundError(Exception)`.
- Produces (in `services/catalog.py`):
  - `defined_names(source: str) -> set[str]` — top-level `def`, `async def`, `class`, and assignment targets, via `ast`.
  - `class Catalog`: `__init__(exercises: list[Exercise])` (kept sorted by `meta.order`, then slug); `get(slug: str) -> Exercise` (raises `ExerciseNotFoundError`); `search(difficulty: Difficulty | None, topic: str | None, pattern: Pattern | None, q: str | None) -> list[Exercise]` (`q` is a case-insensitive substring of the title); `all() -> list[Exercise]`.
  - `load_catalog(root: Path) -> Catalog`.
- Produces (in `main.py`): `EXERCISES_DIR = Path(__file__).resolve().parent.parent / "exercises"`; `create_app(..., exercises_dir: Path = EXERCISES_DIR)` sets `app.state.catalog = load_catalog(root=exercises_dir)`.
- Produces (in `tests/helpers.py`): `write_exercise(root: Path, slug: str = "echo", **overrides: Any) -> Path` — writes a valid minimal exercise (`echo(value)` returning `value`; 2 samples, 3 hidden; `source: null`); `overrides` replace `exercise.json` keys or, under the names `samples`, `hidden`, `starter`, `solution`, whole files. `HIDDEN_SENTINEL = "hidden-sentinel-7f3a"`, used as an argument and an expected value in the default hidden cases.

- [ ] **Step 1: Write the failing tests** in `tests/unit/test_catalog.py`

```python
def test_loads_every_real_exercise() -> None:
    catalog = load_catalog(root=EXERCISES_DIR)
    assert len(catalog.all()) == 51
    assert catalog.get("binary-search").meta.exports == ["find"]

def test_skips_underscore_and_dot_folders(tmp_path) -> None:
    write_exercise(root=tmp_path)
    (tmp_path / "_support").mkdir(); (tmp_path / ".cache").mkdir()
    assert [e.meta.slug for e in load_catalog(root=tmp_path).all()] == ["echo"]
```

Plus one parametrised `test_rejects_invalid_exercise(tmp_path, overrides, message)`: each row writes an exercise with `overrides` and asserts `CatalogError` whose message contains both the file name and `message`:
- `{"slug": "other"}` → `"slug"`
- `{"topics": ["cooking"]}` → `"topics"`
- `{"unknownField": 1}` → `"unknownField"`
- `{"exports": ["echo", "missing"]}` → `"missing"` (not defined in starter/solution)
- `{"entrypoint": "nope"}` → `"entrypoint"`
- `{"samples": [one value case]}` → `"samples"` (fewer than 2)
- `{"samples": [value case, exception case]}` → `"samples"` (all samples must be value cases)
- `{"hidden": [two cases]}` → `"hidden"` (fewer than 3)
- a hidden case with `"function": "nope"` → `"function"`
- `{"timeLimitMs": 0}` → `"timeLimitMs"`

And `test_search_filters(tmp_path)`: three exercises with different difficulty, topic, pattern and title; each filter alone and `q="ECH"` return the expected slugs. `test_get_unknown_slug_raises` → `ExerciseNotFoundError`.

- [ ] **Step 2: Run them to see them fail**

Run: `cd backend && uv run --locked pytest tests/unit/test_catalog.py -v`
Expected: FAIL on the import of `services.catalog`.

- [ ] **Step 3: Implement the models, `defined_names`, `Catalog` and `load_catalog`**

Reading order per folder: `exercise.json`, `prompt.md`, `starter.py`, `solution.py`, `samples.json`, `hidden.json`. Wrap every `ValidationError`, missing file and JSON error into `CatalogError(f"{path}: {field}: {reason}")`, with `field` from the first Pydantic error's `loc` joined by `.`. Cross-checks after parsing: slug equals folder name; `entrypoint in exports`; every export in `defined_names` of both starter and solution; every case `function` in exports; sample and hidden counts.

- [ ] **Step 4: Load the catalog in `create_app`**

Add the `exercises_dir` parameter and `app.state.catalog`. In `tests/api/conftest.py`, add an `exercises_dir` fixture (`tmp_path / "exercises"` with `write_exercise` for `echo`) and pass it to `create_app`. Add a test in `tests/api/test_app.py`: `create_app` with an invalid exercise folder raises `CatalogError` (the app refuses to start).

- [ ] **Step 5: Run unit and API tests**

Run: `cd backend && uv run --locked pytest -m "not integration and not sandbox" -q`
Expected: all pass.

- [ ] **Step 6: Commit**

```bash
git add backend/services/models.py backend/services/catalog.py backend/exceptions.py backend/main.py backend/tests/
git commit -m "VCP-4: Load and validate the exercise catalog at startup"
```

---

### Task 4: The runner harness

`runner/harness.py` is standard library only and runs as `python -I -S`. It must also import cleanly (no work at import) so unit tests can load it by path.

**Files:**
- Modify: `runner/harness.py` (replace the placeholder), `runner/Dockerfile` if the Task 1 transport changed it
- Test: `backend/tests/unit/test_harness.py`

**Interfaces:**
- Consumes: the payload from Task 6: `{"code": str, "timeLimitMs": int, "support": [], "cases": [{"index": int, "function": str, "args": {name: value}}]}`.
- Produces: one JSON line per case on fd 3 (the saved real stdout): `{"index", "status": "ok"|"error"|"timeout", "value"?, "stdout", "error": {"type", "message", "line", "traceback"} | null, "durationMs"}`. Function signatures used by the tests:
  - `serialise(value: object) -> object`
  - `resolve_args(args: dict[str, object], namespace: dict[str, object]) -> list[object]`
  - `run_cases(payload: dict[str, object], emit: Callable[[dict[str, object]], None], capture_dir: str) -> None`
  - `main() -> None` (reads stdin, `os.dup2(1, 3)`, clears `os.environ`, calls `run_cases` with an `emit` that writes to fd 3)

Behaviour `run_cases` must have:
- Executes `code` once with `compile(code, "<solution>", "exec")` in a fresh namespace dict `{"__name__": "solution"}`. If that raises (any `BaseException` except the timer's), the first case gets `status: "error"` with that error and no other case is emitted.
- Per case: looks the function up by name in the namespace at call time (a missing name is a `NameError` result); passes `resolve_args` positionally (`{"$ref": "NAME"}` → `namespace["NAME"]`); runs under `signal.setitimer(signal.ITIMER_REAL, timeLimitMs / 1000)` whose handler raises `_CaseTimeout(BaseException)`; stops after the first `timeout`.
- Redirects fds 1 and 2 to a fresh file in `capture_dir` per case (flush `sys.stdout`/`sys.stderr` before reading back), restores them after, and keeps the first 4,096 bytes decoded with `errors="replace"`.
- `error.message` is `str(exc.args[0])` if `exc.args` else `""`; `line` is the last traceback line number whose filename is `<solution>` (or `None`); `traceback` lists only `<solution>` frames, cut to 4,096 characters. `SystemExit` and `KeyboardInterrupt` are reported as errors like any other exception.
- `serialise` per §4: JSON scalars unchanged except non-finite floats → `{"__repr__": repr(x)}`; `bool` stays `bool`; tuples and lists → lists; sets and frozensets → sorted lists (sorted by `repr` when elements don't compare); dicts with all-`str` keys → dicts; an instance whose class was defined in the user's module (`type(x).__module__ == "solution"`) → `{"__class__": name, **public attributes}`; anything else, and any container nested deeper than 100 levels or seen twice on the current path → `{"__repr__": repr(x)[:4096]}`.

- [ ] **Step 1: Write the failing tests** in `tests/unit/test_harness.py`

Load the module with `importlib.util.spec_from_file_location("harness", REPO_ROOT / "runner" / "harness.py")`. Helper `run(code, cases, time_limit_ms=1000) -> list[dict]` calls `run_cases` with a list-appending `emit` and `tmp_path`.

```python
def test_value_case_returns_serialised_value(tmp_path):
    assert run("def f(a, b): return (a, b)", [case(0, "f", {"x": 1, "y": [2]})])[0] == {
        "index": 0, "status": "ok", "value": [1, [2]], "stdout": "", "error": None, "durationMs": ANY}

def test_args_are_positional_in_listed_order(...): # def f(b, a): return b - a ; args {"first": 5, "second": 2} -> 3
def test_ref_arg_resolves_exported_name(...):     # LIMIT = 3 ; def f(n): return n ; args {"n": {"$ref": "LIMIT"}} -> 3
def test_exception_reports_type_message_and_line(...):  # raise ValueError("value not in array") on line 2 -> type, message, line == 2
def test_exception_without_args_has_empty_message(...)
def test_timeout_stops_after_first_timed_out_case(...): # while True: pass ; 3 cases, 100 ms -> one result, status "timeout"
def test_module_error_fails_first_case_only(...):  # code "1/0" -> one result, ZeroDivisionError
def test_system_exit_is_an_error(...):             # def f(): raise SystemExit(3) -> status "error", type "SystemExit"
def test_missing_function_is_name_error(...)
def test_stdout_is_captured_per_case_and_cut_at_4kb(...): # print("x" * 10_000) -> len(stdout) == 4096 ; next case stdout ""
def test_printed_result_line_is_only_stdout(...):  # print('{"index": 0, "status": "ok", "value": 3}'); return 1 -> value 1
```

And a parametrised `test_serialise(value, expected)` over: `(1, 2)` → `[1, 2]`; `{3, 1}` → `[1, 3]`; `True` → `True`; `float("nan")` → `{"__repr__": "nan"}`; a generator → dict with only `"__repr__"`; a self-containing list → contains a `{"__repr__": ...}` and doesn't recurse forever; `{1: "a"}` → `{"__repr__": "{1: 'a'}"}`.

- [ ] **Step 2: Run them to see them fail**

Run: `cd backend && uv run --locked pytest tests/unit/test_harness.py -v`
Expected: FAIL (`run_cases` not defined).

- [ ] **Step 3: Implement the harness** (functions above; `if __name__ == "__main__": main()`)

- [ ] **Step 4: Run the tests and the image build**

Run: `cd backend && uv run --locked pytest tests/unit/test_harness.py -v && docker build --tag coding-practice-runner:latest ../runner`
Expected: PASS, and the image builds.

- [ ] **Step 5: Commit**

```bash
git add runner/ backend/tests/unit/test_harness.py
git commit -m "VCP-4: Add the runner harness for value and exception cases"
```

---

### Task 5: The judge

**Files:**
- Create: `backend/services/judge.py`
- Modify: `backend/services/models.py`
- Test: `backend/tests/unit/test_judge.py`

**Interfaces:**
- Consumes: `Exercise`, `Case`, `Kind` (Task 3).
- Produces (in `services/models.py`):
  - `Verdict = Literal["accepted", "wrong_answer", "runtime_error", "timeout", "memory_exceeded", "syntax_error", "runner_error"]`
  - `CaseStatus = Literal["passed", "wrong_answer", "runtime_error", "timeout", "memory_exceeded", "not_run"]`
  - `RunError(CamelModel)`: `type: str`, `message: str`, `line: int | None`, `traceback: str`
  - `HarnessResult(CamelModel)`: `index: int`, `status: Literal["ok", "error", "timeout"]`, `value: Any = None`, `stdout: str = ""`, `error: RunError | None = None`, `duration_ms: int`
  - `SandboxOutput(BaseModel)`: `results: list[HarnessResult]`, `ended: Literal["exited", "wall_clock", "oom", "malformed"]`
  - `SampleResult(CamelModel)`: `index`, `status: CaseStatus`, `function: str`, `args: dict[str, Any]`, `expected: Any = None`, `expected_error: ExpectedError | None = None`, `actual: Any = None`, `error: RunError | None = None`, `stdout: str = ""`, `duration_ms: int | None = None`
  - `HiddenSummary(CamelModel)`: `total`, `passed`, `failed`, `errors`, `timeouts`, `not_run: int`, `first_failure: int | None` (1-based ordinal among hidden cases)
  - `SyntaxErrorInfo(CamelModel)`: `message: str`, `line: int | None`, `column: int | None`
  - `JudgeOutcome(BaseModel)`: `verdict`, `passed_count`, `total_count`, `duration_ms: int`, `sample_results: list[SampleResult]`, `hidden_summary: HiddenSummary | None`, `syntax_error: SyntaxErrorInfo | None`
- Produces (in `services/judge.py`):
  - `MAX_CODE_BYTES = 20 * 1024`
  - `check_syntax(code: str) -> SyntaxErrorInfo | None` — catches `SyntaxError` and `ValueError` from `ast.parse`.
  - `values_match(actual: Any, expected: Any, mode: CompareMode) -> bool`
  - `judge(exercise: Exercise, kind: Kind, output: SandboxOutput) -> JudgeOutcome`
  - `syntax_error_outcome(exercise: Exercise, kind: Kind, error: SyntaxErrorInfo) -> JudgeOutcome`

Rules `judge` applies, in case order (`exercise.cases(kind)`):
- Match results to cases by `index`. A value case passes when `status == "ok"` and `values_match(value, expected, case.compare or meta.compare)`; `ok` with a mismatch is `wrong_answer`; `error` is `runtime_error`. An exception case passes when `status == "error"` and the type matches and (`message is None` or the messages are equal); `ok` is `wrong_answer`; a different error is `wrong_answer`. `timeout` is `timeout`.
- Cases without a result: after a `timeout` result → `not_run`. Otherwise by `output.ended`: `wall_clock` → the first is `timeout`; `oom` → the first is `memory_exceeded`; `exited` → the first is `runtime_error` with `RunError(type="SystemExit", message="The process exited before this case finished", line=None, traceback="")`; the rest `not_run`.
- `ended == "malformed"` → verdict `runner_error`, every case `not_run`.
- Verdict: the first non-`passed`, non-`not_run` status decides (`wrong_answer`, `runtime_error`, `timeout`, `memory_exceeded` map to the verdict of the same name); none → `accepted`.
- `total_count` = all cases sent; `passed_count` = passed; `duration_ms` = sum of result `duration_ms`.
- `sample_results` covers the samples only. `hidden_summary` (submit only, else `None`): `failed` counts `wrong_answer`, `errors` counts `runtime_error` and `memory_exceeded`.
- `syntax_error_outcome`: verdict `syntax_error`, every sample `not_run`, `passed_count=0`, `total_count` = all cases, `duration_ms=0`, hidden summary all `not_run` for a submit.
- `values_match`: `exact` is a strict deep equality in which `bool` never equals a number, `int` equals `float` when numerically equal, dicts compare by keys and values, lists in order. `unordered`: when both are lists, compare `sorted(json.dumps(x, sort_keys=True) for x in ...)`; otherwise fall back to `exact`.

- [ ] **Step 1: Write the failing tests** in `tests/unit/test_judge.py`

Build the exercise with `load_catalog` over `write_exercise(...)` and a helper `output(*results, ended="exited")`.

```python
def test_all_passing_submit_is_accepted() -> None   # verdict, passed_count == total_count == 5, hidden_summary.passed == 3
def test_first_failing_case_decides_the_verdict()   # sample 1 wrong_answer, sample 2 runtime_error -> wrong_answer
def test_exception_case_passes_on_matching_type_and_message()
def test_exception_case_with_null_message_ignores_the_message()
def test_exception_case_that_returns_is_a_wrong_answer()
def test_value_case_that_raises_is_a_runtime_error()
def test_cases_after_a_timeout_are_not_run()        # hidden_summary.timeouts == 1, not_run == 2
def test_wall_clock_kill_makes_first_missing_case_a_timeout()
def test_oom_makes_first_missing_case_memory_exceeded()
def test_process_exit_with_missing_results_is_a_runtime_error()  # error.type == "SystemExit"
def test_malformed_output_is_a_runner_error()
def test_run_has_no_hidden_summary_and_counts_samples_only()
def test_hidden_summary_reports_first_failure_ordinal()   # third hidden case fails -> first_failure == 3
def test_hidden_data_never_in_outcome()             # HIDDEN_SENTINEL not in outcome.model_dump_json()
def test_check_syntax_reports_line_and_column()     # "def f(:\n" -> line 1, column not None
def test_check_syntax_rejects_null_bytes()          # "x = 1\0" -> not None
def test_syntax_error_outcome_runs_nothing()
```

And parametrised `test_values_match(actual, expected, mode, matches)`: `(1, 1, exact, True)`, `(True, 1, exact, False)`, `(2, 2.0, exact, True)`, `([1, 2], [2, 1], exact, False)`, `([1, 2], [2, 1], unordered, True)`, `([[1], [2]], [[2], [1]], unordered, True)`, `([1, 1, 2], [1, 2, 2], unordered, False)`, `({"__repr__": "<generator>"}, [1], exact, False)`.

- [ ] **Step 2: Run them to see them fail**

Run: `cd backend && uv run --locked pytest tests/unit/test_judge.py -v`
Expected: FAIL on the import of `services.judge`.

- [ ] **Step 3: Implement the models and `services/judge.py`**

- [ ] **Step 4: Run the tests**

Run: `cd backend && uv run --locked pytest tests/unit/test_judge.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add backend/services/judge.py backend/services/models.py backend/tests/unit/test_judge.py
git commit -m "VCP-4: Add the judge: syntax pre-check, comparison, verdicts and hidden summary"
```

---

### Task 6: The sandbox service and the sandbox suite

**Files:**
- Create: `backend/services/sandbox.py`, `backend/tests/unit/test_sandbox.py`, `backend/tests/conftest.py`, `backend/tests/sandbox/__init__.py`, `backend/tests/sandbox/conftest.py`, `backend/tests/sandbox/test_runner.py`
- Modify: `backend/tests/integration/conftest.py` (move `database_url`, `alembic_config` and `engine` into `tests/conftest.py` so the sandbox suite can use them in Task 8; keep the marker hook and `client` there), `backend/pyproject.toml` and `uv.lock` (`uv add --dev types-docker` if mypy reports missing stubs for `docker`), `backend/exceptions.py`, `backend/services/models.py`, `backend/main.py`

**Interfaces:**
- Consumes: `Exercise`, `Kind`, `HarnessResult`, `SandboxOutput` (Tasks 3, 5); the transport recorded in Task 1.
- Produces (in `services/models.py`): `RunnerStatus(CamelModel)`: `available: bool`, `reason: str | None`.
- Produces (in `exceptions.py`): `RunnerUnavailableError(Exception)` with attribute `reason: str`.
- Produces (in `services/sandbox.py`):
  - Constants: `RUNNER_IMAGE = "coding-practice-runner:latest"`, `RUNNER_LABEL = "coding-practice.runner"`, `MAX_RESULT_BYTES = 512 * 1024`, `WALL_CLOCK_SLACK_SECONDS = 3`, `WALL_CLOCK_CAP_SECONDS = 30`, `STATUS_CACHE_SECONDS = 10`.
  - `build_payload(exercise: Exercise, kind: Kind, code: str) -> dict[str, Any]` — cases as `{index, function, args}` only.
  - `wall_clock_seconds(exercise: Exercise, kind: Kind) -> float` — `min(len(cases) * time_limit_ms / 1000 + 3, 30)`.
  - `container_options() -> dict[str, Any]` — every Global Constraints setting, plus `stdin_open=True`, `stdin_once=True`, `tty=False`, `environment={}`, `labels={RUNNER_LABEL: "1"}`, `detach=True` as the chosen transport needs.
  - `parse_results(raw: bytes) -> list[HarnessResult] | None` — `None` when over `MAX_RESULT_BYTES`, not UTF-8, any line not a valid `HarnessResult`, or an index repeated.
  - `class Sandbox(Protocol)`: `status() -> RunnerStatus`; `run(payload: dict[str, Any], wall_clock: float) -> SandboxOutput`.
  - `class DockerSandbox`: `__init__(client_factory: Callable[[], DockerClient], clock: Callable[[], float] = time.monotonic)`. `status()` pings and inspects `RUNNER_IMAGE`, caching the answer for 10 s by `clock`; reasons `"Docker is not reachable"` and `"the runner image coding-practice-runner:latest is missing"`. `run()` creates the container, sends the payload, starts it, waits with the wall clock measured from just before `start()`, kills it on timeout (`ended="wall_clock"`), reads `State.OOMKilled` after `reload()` (`ended="oom"`), streams stdout logs stopping past `MAX_RESULT_BYTES`, parses (`None` → `ended="malformed"`), and always calls `remove(force=True)` in `finally`. A `docker.errors.DockerException` before the container starts raises `RunnerUnavailableError`.
- Produces (in `main.py`): `app.state.sandbox = DockerSandbox(client_factory=docker.from_env)` (lazy: nothing connects until first use).

- [ ] **Step 1: Write the failing unit tests** in `tests/unit/test_sandbox.py`, against a hand-written `FakeDockerClient` (records `create` kwargs; fake container with scripted `wait`, `logs`, `attrs`, and a `removed` flag)

```python
def test_container_options_apply_every_setting():
    options = container_options()
    assert options["network_mode"] == "none"
    assert options["user"] == "10001:10001"
    assert options["cap_drop"] == ["ALL"] and options["security_opt"] == ["no-new-privileges"]
    assert options["privileged"] is False and options["read_only"] is True
    assert options["tmpfs"] == {"/tmp": "size=16m,noexec,nosuid"}
    assert options["mem_limit"] == options["memswap_limit"] == "256m"
    assert options["nano_cpus"] == 1_000_000_000 and options["pids_limit"] == 64
    assert {(u.name, u.soft, u.hard) for u in options["ulimits"]} == {("nofile", 64, 64), ("fsize", 1_048_576, 1_048_576)}
    assert options["environment"] == {} and "volumes" not in options and "mounts" not in options

def test_payload_has_no_expected_outputs()      # HIDDEN_SENTINEL as expected not in json.dumps(build_payload(..., "submit", ...)); args sentinel is present
def test_run_payload_has_samples_only()
def test_wall_clock_is_capped_at_30_seconds()   # 20 cases x 2000 ms -> 30 ; 2 cases x 2000 ms -> 7
def test_run_removes_the_container_on_success()
def test_run_removes_the_container_when_reading_fails()   # logs raises -> exception propagates, removed is True
def test_wait_timeout_kills_and_reports_wall_clock()
def test_oom_killed_reports_oom()
def test_oversized_or_garbled_output_is_malformed()  # 600 KB of output; a non-JSON line; a duplicated index
def test_status_caches_for_ten_seconds()        # FakeClock: 2 calls within 10 s -> 1 ping; after 11 s -> 2 pings
def test_status_reports_missing_image()
def test_status_reports_docker_unreachable()    # client_factory raises DockerException
```

- [ ] **Step 2: Run them to see them fail**

Run: `cd backend && uv run --locked pytest tests/unit/test_sandbox.py -v`
Expected: FAIL on the import of `services.sandbox`.

- [ ] **Step 3: Implement `services/sandbox.py`** and wire `app.state.sandbox` in `create_app`

- [ ] **Step 4: Run the unit tests**

Run: `cd backend && uv run --locked pytest tests/unit/test_sandbox.py -v`
Expected: PASS.

- [ ] **Step 5: Write the sandbox suite**

`tests/sandbox/conftest.py`: mark everything under it `sandbox` (same hook as the integration conftest); a session fixture builds the image with `docker.from_env().images.build(path=str(REPO_ROOT / "runner"), tag=RUNNER_IMAGE)`; a `sandbox` fixture returns `DockerSandbox(client_factory=docker.from_env)`; a helper `judge_code(exercise, kind, code) -> JudgeOutcome` runs `build_payload` → `sandbox.run` → `judge`. An autouse fixture asserts no container with `RUNNER_LABEL` remains after each test.

`tests/sandbox/test_runner.py`:

```python
@pytest.mark.parametrize("slug", [e.meta.slug for e in REAL_CATALOG.all()])
def test_solution_is_accepted(slug): assert judge_code(ex(slug), "submit", ex(slug).solution).verdict == "accepted"

@pytest.mark.parametrize("slug", ...)
def test_starter_is_rejected(slug): assert judge_code(ex(slug), "submit", ex(slug).starter).verdict != "accepted"

def test_binary_search_value_error_cases_pass()     # solution: every hidden case passes, incl. the 5 ValueError ones
def test_infinite_loop_ends_after_one_case_limit()  # while True: pass ; elapsed < time_limit + 3 s ; verdict timeout ; rest not_run
def test_swallowed_timeout_is_stopped_by_the_wall_clock()  # while True: try: ... except BaseException: pass -> timeout
def test_runs_as_non_root()                         # def f(v): import os; return os.getuid() -> 10001
def test_has_no_network()                           # socket.create_connection(("1.1.1.1", 53), 2) raises OSError
def test_environment_is_empty()                     # dict(os.environ) == {}
def test_root_filesystem_is_read_only()             # open("/x", "w") raises OSError
def test_no_docker_socket_or_exercise_files()       # not os.path.exists("/var/run/docker.sock") and not os.path.exists("/app/exercises")
def test_printed_fake_result_does_not_forge()       # prints a passing result line, returns wrong value -> wrong_answer
def test_os_exit_is_a_runtime_error()               # os._exit(0) -> runtime_error, error.type == "SystemExit"
```

The probe tests use a `write_exercise` exercise whose solution is replaced by the probe code and whose expected value is what the probe should return.

- [ ] **Step 6: Run the sandbox suite**

Run: `cd backend && uv run --locked pytest -m sandbox -v`
Expected: PASS, including all 51 accepted and 51 rejected. A failing reference solution is an exercise or harness bug: fix it before going on, and do not loosen the test.

- [ ] **Step 7: Run every non-Docker suite and the checks**

Run: `cd backend && uv run --locked ruff check . && uv run --locked ruff format --check . && uv run --locked mypy && uv run --locked pytest -m "not integration and not sandbox" -q`
Expected: clean, all pass.

- [ ] **Step 8: Commit**

```bash
git add backend/services/sandbox.py backend/services/models.py backend/exceptions.py backend/main.py backend/tests/ backend/pyproject.toml backend/uv.lock
git commit -m "VCP-4: Run code in a locked-down container through the sandbox service"
```

---

### Task 7: Drafts, attempts and status persistence

**Files:**
- Create: `backend/repositories/draft.py`, `backend/repositories/attempt.py`, `backend/services/attempts.py`, `backend/migrations/versions/<generated>_check_hidden_summary_matches_kind.py`
- Modify: `backend/repositories/models.py`, `backend/services/models.py`, `backend/exceptions.py`, `.claude/rules/database.md`
- Test: `backend/tests/integration/test_attempts.py`, `backend/tests/integration/test_constraints.py`

**Interfaces:**
- Consumes: `Catalog`, `Exercise`, `Kind`, `JudgeOutcome`, `SampleResult`, `HiddenSummary`, `SyntaxErrorInfo` (Tasks 3, 5); `check_syntax`, `judge`, `syntax_error_outcome` (Task 5); `Sandbox`, `build_payload`, `wall_clock_seconds` (Task 6).
- Produces (in `repositories/draft.py`): `upsert_draft(session: Session, user_id: int, exercise_slug: str, code: str) -> None` (`INSERT ... ON CONFLICT (user_id, exercise_slug) DO UPDATE SET code, updated_at = now()`); `get_draft(session, user_id, exercise_slug) -> str | None`.
- Produces (in `repositories/attempt.py`): `create_attempt(session, user_id: int, exercise_slug: str, kind: str, code: str, verdict: str, passed_count: int, total_count: int, sample_results: list[dict[str, Any]], hidden_summary: dict[str, Any] | None, duration_ms: int) -> Attempt`; `list_attempts(session, user_id, exercise_slug: str | None, before: int | None, limit: int) -> list[Attempt]` (newest first by `id`, `id < before`); `get_attempt(session, user_id, attempt_id) -> Attempt | None`; `slug_progress(session, user_id) -> dict[str, bool]` (slug → whether an accepted submit exists).
- Produces (in `services/models.py`): `ExerciseStatus = Literal["solved", "attempted", "not_started"]`; `AttemptSummary(BaseModel)`: `id`, `slug`, `title`, `difficulty`, `kind`, `verdict`, `passed_count`, `total_count`, `duration_ms`, `created_at: datetime`; `AttemptDetail(AttemptSummary)`: adds `code`, `sample_results: list[SampleResult]`, `hidden_summary: HiddenSummary | None`, `syntax_error: SyntaxErrorInfo | None` (recomputed with `check_syntax(code)` when `verdict == "syntax_error"`; nothing extra is stored); `AttemptPage(BaseModel)`: `items: list[AttemptSummary]`, `next_before: int | None` (the last item's id when `len(items) == limit`).
- Produces (in `exceptions.py`): `AttemptNotFoundError(Exception)`.
- Produces (in `services/attempts.py`):
  - `judge_and_record(engine: Engine, sandbox: Sandbox, user_id: int, exercise: Exercise, kind: Kind, code: str) -> AttemptDetail` — `sandbox.status()` unavailable → `RunnerUnavailableError(reason)`; syntax check; sandbox run (no database connection held); then one `session_scope` that upserts the draft and creates the attempt.
  - `save_draft(session, user_id, slug, code) -> None`, `get_draft(session, user_id, slug) -> str | None`
  - `statuses(session, user_id) -> dict[str, ExerciseStatus]` (slugs with no attempt are absent; callers default to `not_started`)
  - `list_attempts(session, catalog: Catalog, user_id, slug: str | None, before: int | None, limit: int) -> AttemptPage` — rows whose slug is no longer in the catalog are skipped.
  - `get_attempt(session, catalog, user_id, attempt_id) -> AttemptDetail` — raises `AttemptNotFoundError` for a missing, another user's, or removed-exercise attempt.

- [ ] **Step 1: Add the CHECK constraint**

On `Attempt`, add `CheckConstraint(sqltext="(kind = 'submit') = (hidden_summary IS NOT NULL)", name="hidden_summary")`. Autogenerate does not detect CHECK constraints: create the revision with `uv run --locked alembic revision -m "check hidden summary matches kind"` and write `op.create_check_constraint` / `op.drop_constraint` by hand, using the convention name `ck_attempts_hidden_summary`. Fix the `Attempt.total_count` docstring to "Cases sent to the runner, including any not run". Update `.claude/rules/database.md`: the `attempts` table rows, the new constraint, and the Status line naming this migration.

- [ ] **Step 2: Write the failing integration tests** in `tests/integration/test_attempts.py` (use the `engine` fixture, `session_scope`, users created through `repositories.user.create_user`, and a `FakeSandbox` in `tests/helpers.py` that returns scripted `SandboxOutput`s and an `available` flag)

```python
def test_judge_and_record_saves_draft_and_attempt_together()
def test_draft_upsert_replaces_code_and_moves_updated_at()     # the drafts key and updated_at deferred from VCP-2
def test_syntax_error_starts_no_sandbox_and_is_recorded()      # FakeSandbox.runs == 0 ; detail.syntax_error.line == 1
def test_unavailable_runner_raises_and_saves_nothing()
def test_statuses_solved_attempted_not_started()               # accepted submit -> solved ; run only -> attempted ; accepted run only -> attempted
def test_list_attempts_newest_first_with_next_before()         # 3 attempts, limit 2 -> 2 items, next_before == second id ; before=that -> 1 item, None
def test_list_attempts_filters_by_slug()
def test_another_users_attempt_is_not_found()
def test_attempt_for_removed_exercise_is_skipped_and_not_found()
```

In `tests/integration/test_constraints.py` add `test_run_with_hidden_summary_is_rejected` and `test_submit_without_hidden_summary_is_rejected` (`IntegrityError`).

- [ ] **Step 3: Run them to see them fail**

Run: `cd backend && uv run --locked pytest tests/integration/test_attempts.py tests/integration/test_constraints.py -v`
Expected: FAIL on the imports of the new repositories.

- [ ] **Step 4: Implement the repositories and `services/attempts.py`**

- [ ] **Step 5: Run the integration suite** (the migration round trip and `alembic check` cover the new revision)

Run: `cd backend && uv run --locked pytest -m integration -q`
Expected: all pass.

- [ ] **Step 6: Commit**

```bash
git add backend/repositories/ backend/services/ backend/exceptions.py backend/migrations/versions/ backend/tests/ .claude/rules/database.md
git commit -m "VCP-4: Store drafts and attempts, and derive exercise status"
```

---

### Task 8: The exercises, attempts and runner API

**Files:**
- Create: `backend/api/exercises.py`, `backend/api/attempts.py`, `backend/api/runner.py`, `backend/tests/api/test_exercises.py`, `backend/tests/api/test_attempts.py`, `backend/tests/api/test_runner.py`, `backend/tests/integration/test_exercises_flow.py`, `backend/tests/sandbox/test_end_to_end.py`
- Modify: `backend/api/__init__.py`, `backend/api/dependencies.py`, `backend/api/schemas.py`, `backend/tests/api/conftest.py`

**Interfaces:**
- Consumes: everything in Tasks 3–7.
- Produces (in `api/dependencies.py`): `CatalogDep = Annotated[Catalog, Depends(get_catalog)]`, `SandboxDep = Annotated[Sandbox, Depends(get_sandbox)]`, `EngineDep = Annotated[Engine, Depends(get_engine)]`, each reading `request.app.state`.
- Produces (in `api/schemas.py`): `ExerciseSummaryResponse` (`slug`, `title`, `difficulty`, `topics`, `pattern`, `status`); `ExerciseListResponse` (`items`); `ExerciseDetailResponse` (summary fields plus `prompt`, `examples`, `constraints`, `entrypoint`, `starter`, `samples: list[ValueCase]`, `draft: str | None`, `source`, `time_limit_ms`); `CodeRequest` (`code: str` with an `AfterValidator` enforcing `MAX_CODE_BYTES` in UTF-8 bytes); `SolutionResponse` (`code`); `AttemptSummaryResponse`, `AttemptListResponse` (`items`, `next_before`), `AttemptDetailResponse` (mirroring `AttemptSummary`/`AttemptDetail`/`AttemptPage`); `RunnerStatusResponse` (`available`, `reason`).
- Routes, all in the `protected` list:

| Route | Behaviour |
|---|---|
| `GET /api/exercises?difficulty=&topic=&pattern=&q=` | `Catalog.search`, with each item's status from `attempts.statuses` |
| `GET /api/exercises/{slug}` | Detail, the user's draft and status. 404 for an unknown slug |
| `PUT /api/exercises/{slug}/draft` | `CodeRequest` → 204 |
| `GET /api/exercises/{slug}/solution` | `SolutionResponse` with `solution.py` |
| `POST /api/exercises/{slug}/run` · `/submit` | `CodeRequest` → 200 `AttemptDetailResponse`. `RunnerUnavailableError` → 503 with the Global Constraints message. These routes take `EngineDep`, not `DbSession`, so no connection is held during the sandbox run |
| `GET /api/attempts?slug=&before=&limit=` | `limit` 1–50, default 20 → `AttemptListResponse` |
| `GET /api/attempts/{id}` | `AttemptDetailResponse`; 404 via `AttemptNotFoundError` |
| `GET /api/runner/status` | Always 200 `RunnerStatusResponse` |

- [ ] **Step 1: Write the failing API tests** (no database: the `signed_in` fixture, the `echo` test exercise, a `FakeSandbox` on `app.state.sandbox`, and `monkeypatch` on `services.attempts` functions where a route would otherwise touch the database)

```python
def test_list_filters_and_reports_status()           # statuses stubbed: {"echo": "solved"}
def test_detail_has_samples_but_no_hidden_data()     # HIDDEN_SENTINEL not in response.text
def test_unknown_slug_is_404_on_every_slug_route()   # parametrised over GET detail, PUT draft, GET solution, POST run, POST submit
def test_code_over_20_kb_is_422()                    # "é" * 10_241 (20,482 bytes) -> 422 ; "a" * 20_480 -> not 422
def test_run_returns_503_with_setup_message_when_runner_unavailable()
def test_submit_response_carries_only_the_hidden_summary()   # sentinel not in response.text ; hiddenSummary keys exactly {total, passed, failed, errors, timeouts, notRun, firstFailure}
def test_runner_status_reports_reason()
def test_attempt_limit_over_50_is_422()
def test_new_routes_require_sign_in()                # without signed_in: every new route -> 401
```

The existing camelCase OpenAPI test and the "every protected route has `get_current_user`" test must keep passing with the new routers.

- [ ] **Step 2: Run them to see them fail**

Run: `cd backend && uv run --locked pytest tests/api -v`
Expected: the new tests FAIL with 404s (routes not registered).

- [ ] **Step 3: Implement the schemas, dependencies and the three routers, and register them as protected**

- [ ] **Step 4: Run the API tests**

Run: `cd backend && uv run --locked pytest tests/api -v`
Expected: PASS.

- [ ] **Step 5: Write the flow tests**

`tests/integration/test_exercises_flow.py` (real PostgreSQL, `FakeSandbox`): sign up, save a draft, read it back in the detail; submit an accepted outcome, then the list shows `solved`; the attempt appears in `GET /api/attempts?slug=echo` and opens by id; a second user gets 404 for it.

`tests/sandbox/test_end_to_end.py` (real PostgreSQL and the real runner image, the real catalog; uses the `engine` fixture now in `tests/conftest.py`):

```python
def test_binary_search_through_the_api(client):
    sign_up(client)
    starter = client.post("/api/exercises/binary-search/submit", json={"code": STARTER}).json()
    assert starter["verdict"] != "accepted"
    solved = client.post("/api/exercises/binary-search/submit", json={"code": SOLUTION}).json()
    assert solved["verdict"] == "accepted"
    assert solved["hiddenSummary"] == {"total": 9, "passed": 9, "failed": 0, "errors": 0, "timeouts": 0, "notRun": 0, "firstFailure": None}
    assert client.get("/api/exercises/binary-search").json()["status"] == "solved"
```

- [ ] **Step 6: Run every suite and the checks**

Run: `cd backend && uv run --locked ruff check . && uv run --locked ruff format --check . && uv run --locked mypy && uv run --locked pytest -m "not integration and not sandbox" -q && uv run --locked pytest -m integration -q && uv run --locked pytest -m sandbox -q`
Expected: clean, all pass.

- [ ] **Step 7: Verify on the running stack** (the "done when" of VCP-4)

Start the stack with `scripts/start-mac.sh`. Use the fresh-volume recipe from `CLAUDE.md` (a second compose project on port 8012) so the owner's data is untouched. With `curl -c/-b` a cookie jar: sign up, `GET /api/runner/status` → `{"available": true, ...}`, submit `exercises/binary-search/starter.py` → not accepted, submit `solution.py` → `accepted` with 9/9 hidden passed. Then stop Docker's proxy (`docker compose -p <name> stop docker-proxy`), wait 10 s for the cache, and check Run returns 503 with the setup message. Tear down that project with `down --volumes`.

- [ ] **Step 8: Commit**

```bash
git add backend/api/ backend/tests/
git commit -m "VCP-4: Add the exercises, attempts and runner API"
```

---

### Task 9: Review, documentation and the PR

**Files:**
- Modify: `CLAUDE.md`, `PLAN.md`, `.claude/rules/python-api-conventions.md`, and whatever the review changes

- [ ] **Step 1: Run the `python-reviewer` agent on the backend diff** (`git diff main...HEAD -- backend/ runner/`), fix every finding or record a deliberate deferral in `CLAUDE.md`, then re-run Task 8 Step 6.

- [ ] **Step 2: Update the docs**

- `PLAN.md`: tick every Phase 3 box; in the spec, record the decisions this plan made: the 18 pattern slugs (§4), `firstFailure` in the hidden summary and the process-exit rule (§5), `total_count` counting cases not run and the `ck_attempts_hidden_summary` CHECK (§6), and the payload transport from Task 1 (§5).
- `.claude/rules/python-api-conventions.md`: `app.state.catalog` and `app.state.sandbox`, `CatalogDep`/`SandboxDep`/`EngineDep`, run and submit taking `EngineDep` instead of `DbSession`, `FakeSandbox` and `write_exercise` in `tests/helpers.py`, the Postgres fixtures now in `tests/conftest.py`, and the sandbox suite building the runner image itself.
- `CLAUDE.md`: Phase 3 row → `PR open` with the PR number; the implementation status paragraph (exercises API and sandbox now exist); the sandbox suite command `uv run --locked pytest -m sandbox` under Commands; the VCP-2 deferrals removed (done here); any gotchas met along the way.

- [ ] **Step 3: Commit, push and open the PR** through the github connector (no `gh` here), titled `VCP-4: Run and Submit backend`, with a summary, the test commands and results, the end-to-end verification from Task 8 Step 7, and any upstream exercise drift from Task 2. End the body with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`. Move VCP-4 to In Review in Jira, then bind the PR with the ccd_pr tools.
