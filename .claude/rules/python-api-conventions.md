---
paths:
  - "backend/**"
---

# Coding practice backend conventions

The general rules for Python code are in the user-level `~/.claude/rules/python-conventions.md`, with migrations in the `alembic-migrations` skill. This file adds what is specific to this project's `backend/` and wins where the two differ.

- The Python project is `backend/` (a uv project, FastAPI, Python 3.14). Run checks from there.
- Common exceptions shared across packages live in `backend/exceptions.py`; service models in `backend/services/models.py`.
- The camelCase base model is `CamelModel` in `backend/services/models.py`. API schemas and the exercise file models (`exercise.json`) subclass it. Argument names inside test cases are data and stay as written.
- Exercises come from the repo-root `exercises/` folder (`/app/exercises` in Docker), loaded and validated at startup by `services/catalog.py`. Add or change an exercise there, never in code.
- Hidden cases never leave the backend: no response schema, LLM message or sandbox payload carries their expected outputs, and responses carry only their summary. Tests enforce this. The exception is a script line that compares with an object of the user's own class (PLAN.md §5).
- `authoring/` holds the developer tools for writing exercises (PLAN.md §12). It may use `services/`, the app never imports it, and it is left out of the Docker image. Its own exception and models live in the package.
- Untrusted code runs only through `runner_service/`, the only code that reaches Docker (PLAN.md §5). It runs as its own container from the app's image. Every container setting is in `runner_service/container.py`. The app uses `services/remote_sandbox.py`; the `Sandbox` protocol and the payload are in `services/sandbox.py`. Comparison with expected outputs happens in `services/judge.py`, outside the sandbox.
- `runner/supervisor.py`, `runner/harness.py` and `services/compile_code.py` run as standalone scripts with the standard library only, so they import nothing from the project and keep their own exceptions.
- The catalog and the code runner are `app.state.catalog` and `app.state.sandbox`, reached through `CatalogDep` and `SandboxDep`. Run and Submit take `EngineDep` instead of `DbSession`, so that no database connection is held while the sandbox runs.
- Invalid requests are answered by the `RequestValidationError` handler in `main.py`: a 422 with each problem's `loc`, `msg` and `type`, never the input.
- Stub the LLM at `services.tutor._complete` and Docker at `DockerSandbox`'s client factory (`runner_service/docker_sandbox.py`), or the whole sandbox with `FakeSandbox`. No unit or API test calls a provider or needs Docker.
- Generated migrations keep ruff's formatting of Alembic's output; the one-item-per-line and keyword-argument rules don't apply to them.
- Persistence follows [database.md](database.md) and the user-level database rule; integration tests cover their guarantees against PostgreSQL.
- Routes live in one module per feature under `api/` (`health`, `auth`, `exercises`, `attempts`, `progress`, `runner`, `timed_run`, `tutor`, `course`), assembled in `api/__init__.py`. Each route maps service exceptions to `HTTPException` itself.
- Every feature router except `health` and `auth` goes in the `protected` list in `api/__init__.py`, which adds `get_current_user` (`api/dependencies.py`) to all its routes; an API test fails if an `/api` route outside health and auth lacks it. Routes that need the user take `CurrentUser`. It reads the `practice_session` cookie with its own short database session. Services and repositories receive the user id explicitly, and every user-data query filters by it (PLAN.md §10).
- The tutor's settings are read once from `LLM_*` into `app.state.tutor_settings`, reached through `TutorSettingsDep`. `services/tutor.build_messages` is the only place that builds LLM messages, from `tutor_context.py` and `tutor_prompts.py`. Path routes that take a slug can use `ExerciseDep`, which answers 404 for an unknown one.
- The essentials course (`exercises/course.json` and `exercises/_lessons/`) is loaded by `services/course.py` into `app.state.course`, reached through `CourseDep`.
- The failed sign-in limiter is `app.state.sign_in_limiter` (`services/rate_limit.py`), reached through `SignInLimiter`; `ALLOW_SIGNUP` is read once into `app.state.allow_sign_up`.
- API tests run without a database: the `signed_in` fixture overrides the current-user dependency, and limit tests swap the sign-in limiter on `app.state`. Anything that needs real rows is an integration test.
- Test markers: `integration` (PostgreSQL via testcontainers) and `sandbox` (the real runner image). Both need Docker. The sandbox suite builds the runner image itself. Shared values and builders go in `tests/helpers.py`, such as `FakeSandbox` (scripted runner outputs) and `write_exercise` (a minimal exercise folder). The PostgreSQL fixtures are in `tests/conftest.py`, shared by the integration and sandbox suites.
