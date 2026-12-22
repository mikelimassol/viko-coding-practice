# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A local-first Python coding interview practice app for the owner's senior Python interview prep. `AGENTS.md` imports this file.

`PLAN.md`, included below, holds the spec (§1–16) and the phased implementation checklist. Tick the checkboxes as work is done, and keep the spec in sync when a decision changes.

## Development process

Follow the development process and the rules for keeping this file up to date in the user-level `~/.claude/CLAUDE.md`. The Python backend will be `backend/`, and one Jira ticket and PR covers each PLAN.md phase.

**Jira project:** VCP on mikelimassol.atlassian.net (board: VCP board). Tickets are labelled `v1`, `v2` or `v3`; the phase-to-ticket mapping is in the status table below. Phase 12's setup and batches A–F are subtasks VCP-12 to VCP-18.

## Implementation status

The foundation is built (Phase 1): `backend/` (app factory, health check, all five tables and their migration), `frontend/` (a static Next.js shell), the Docker stack and the start and stop scripts. Accounts are built (Phase 2, VCP-3, PR #9): email and password sign-up that closes after the first user, sign-in with a failed-attempt limit, DB-backed sessions, `/login/` and `/signup/`, the signed-out redirect, and `python -m cli reset-password`. The Run and Submit backend is built (Phase 3, VCP-4, PR #10): the exercise catalog, the exercises, attempts and runner API, the `runner/` harness image and the Docker sandbox. The library and workspace UI are built (Phase 4, VCP-19, PR #12): filters and a grouped view at `/`, and at `/problem/?slug=` the prompt, editor, results, autosave, Show solution and a basic Attempts tab, with a Playwright suite in `e2e/`. The first 8 original exercises and the tools for writing more are built (Phase 10, VCP-20, PR #14, done before Phase 5). `exercises/` also holds 51 MIT-licensed Exercism exercises imported by `scripts/import_exercism.py` (PLAN.md §12). The sandbox is hardened (Phase 5, VCP-5, PR #15): a supervisor process in the container, a runner service that alone reaches Docker, at most two runs at once, and a syntax check with its own limits. Class-based exercises are built (Phase 11, VCP-8, PR #17): script cases from the harness to the UI, and 33 more Exercism exercises, 92 in total. The groundwork for the v3 exercises is built (VCP-12): linked list and tree types, and authoring tools that also build class-based exercises. Batch A (VCP-13) adds 7 exercises on arrays, two pointers and sliding windows, batch B (VCP-14) 8 on stacks, binary search and bits, batch C (VCP-15) 8 on linked lists and heaps, batch D (VCP-16) 10 on trees and tries, batch E (VCP-17) 8 on backtracking and graphs, and batch F (VCP-18) 11 on dynamic programming, greedy and intervals, 144 in total. The exercises for the missing NeetCode 150 techniques are built (VCP-22): 42 in 6 groups, 186 in total. The 12 exercises often asked in interviews are built (VCP-26), 198 in total, so all the exercises are written. The library can show only the interview favourites (VCP-27), listed in `exercises/favourites.json`. `docs/neetcode-coverage.md` matches all 150 names to our exercises. The attempt history is built (Phase 7, VCP-7): paging, Load into editor and Compare with current in the Attempts tab, and `/submissions/` with a progress header and filters. Timed test mode is built (Phase 8, VCP-21): a time limit you choose, a countdown, Get help, and the best time in the workspace and the library. Every solution has an explanation (VCP-23) and a dry run of each sample beside it. The AI tutor is built (Phase 16, VCP-6): a toolbar button and a chat drawer with hints, reviews, a mock interview, chat and a full solution on request, greyed out without `LLM_API_KEY`. The essentials course is built (Phase 15, VCP-24): `/course/` with 53 exercises in 18 chapters, a lesson for each, progress and Continue. The final checks are done (Phase 9, VCP-10, PR #41): e2e scenarios for accounts and every verdict, the full suite passing, and a README with setup, accounts and checks, so every ticket is built. The GitHub repository is `mikelimassol/viko-coding-practice`; the Jira project is VCP.

| Version | Phase | Goal | Ticket | Status | PR |
|---|---|---|---|---|---|
| v1 | 0 | Project setup, `.env.example`, `.claude/` rules and skill, 51 Exercism exercises | VCP-1 | Merged | #1, #2, #3, #5, #7, #8 |
| v1 | 1 | Foundation: backend, PostgreSQL + Alembic, Next.js shell, Docker, scripts | VCP-2 | Merged | #6 |
| v1 | 2 | Accounts: sign-up (closes after the first user), sign-in, sessions | VCP-3 | Merged | #9 |
| v1 | 3 | Run and Submit backend: `binary-search` end to end through the API, sandbox, judge, `exports` rename | VCP-4 | Merged | #10 |
| v1 | 4 | Library and workspace UI, Show solution button, Playwright and the exercise page check | VCP-19 | Merged | #12 |
| v2 | 10 | 8 core pattern exercises (heaps, intervals, graphs, sliding window, two pointers) and the authoring scripts | VCP-20 | Merged | #14 |
| v1 | 5 | Sandbox hardening and limits | VCP-5 | Merged | #15 |
| v1 | 7 | Attempt history: Attempts tab and `/submissions/` page | VCP-7 | Merged | #34 |
| v1 | 8 | Timed test mode: your own time limit, no tutor or solution, best time per exercise | VCP-21 | Merged | #35 |
| v1 | 9 | E2E verification and README (v1 release) | VCP-10 | Merged | #41 |
| v2 | 11 | Class-based exercises: script cases, 33 more Exercism exercises | VCP-8 | Merged | #17 |
| v2 | – | Exercise tests cover every function: better samples, and our own hidden cases for imported exercises | VCP-25 | Merged | #18 |
| v3 | 12 | 52 more original pattern exercises in 6 batches (subtasks VCP-12 to VCP-18) | VCP-11 | Merged | #19, #20, #21, #22, #23, #24, #25 |
| v3 | 13 | 42 original exercises for the NeetCode 150 techniques still missing, in 6 groups | VCP-22 | Merged | #26, #27, #28, #29, #30, #31 |
| v3 | 14 | A detailed explanation of every solution, once all exercises are written | VCP-23 | Merged | #36, #37, #38 |
| v3 | 15 | Essentials course: about 50 exercises by pattern, easy to hard, with short lessons | VCP-24 | Merged | #40 |
| v3 | 16 | AI tutor (toolbar button; greyed out with a warning popup when `LLM_API_KEY` is unset) | VCP-6 | Merged | #39 |
| v3 | 17 | 12 more original exercises often asked in interviews | VCP-26 | Merged | #32 |
| v3 | 18 | Interview favourites: a filter and badge for 48 exercises | VCP-27 | Merged | #33 |
| – | – | Resizable columns, phone layout, new look and dark mode (asked for in conversation, no ticket) | – | Merged | #43 |
| – | – | Dry runs of the samples, drawn step by step beside each solution (asked for in conversation, no ticket), for all 198 exercises, one PR per batch | – | Merged | #44, #45, #46, #47, #48, #49, #50, #51, #52 |
| – | – | The filters of the library and `/submissions/` are remembered (asked for in conversation, no ticket) | – | In review | #53 |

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

- **GitHub Actions** (PR #4): `claude-code-review.yml` reviews every PR on open and on each push, and `claude.yml` answers `@claude` mentions. `e2e.yml` (VCP-8) runs the whole Playwright suite on PRs that touch the app, the runner or the exercises.
- **Docker build context:** the repo root, trimmed by `.dockerignore` to `backend/` (without tests), `exercises/` and `frontend/`. A new top-level folder is sent to the build unless it is added there.
- **Database:** PostgreSQL 17 with SQLAlchemy 2.x and Alembic. Integration tests run against real PostgreSQL through testcontainers; unit and API tests use no database.
- **Reference project:** the app factory, sessions, migrations setup, Docker files and scripts follow `viko-prelegal` (`~/Workspace/projects/viko-prelegal`).
- **Frontend:** a Next.js static export served by FastAPI, styled with Tailwind 4, with the source in `frontend/src/`. TypeScript stays on 6.0.x until `eslint-config-next` supports 7.
- **Health check:** `/api/health` queries the database and returns 503 when it is down, so the `app` container turns unhealthy with it.
- **Node image:** Docker Hub can lag behind Node releases, so check that a `node:` tag exists before raising it in the `Dockerfile`.
- **`.env`:** `LLM_API_KEY` is the OpenAI key copied from `viko-prelegal/.env`. `POSTGRES_PASSWORD` is a fresh random hex value, so it is safe in a URL.
- **Accounts** (2026-12-17): email and password with DB-backed sessions, modelled on `viko-prelegal`'s VIKO-7. The owner is the only user for now, so sign-up closes once the first account exists (`ALLOW_SIGNUP=true` reopens it), only failed sign-ins are rate limited, and password reset is a CLI command. Every run and submit is stored, and the history shows only submits by default.
- **Exercises** (2026-12-17): no LeetCode or NeetCode content, because of copyright and LeetCode's terms. VCP-22 uses the NeetCode 150 only as a checklist of techniques, never its text, code or tests; keep `docs/neetcode-coverage.md` out of the app, because it gives the approach away. 84 Exercism Python exercises (MIT) are imported by `scripts/import_exercism.py`, which parses the track's tests with `ast` and never runs the clone. Keep `exercises/LICENSE-exercism`. The sandbox suite checks that every reference solution is accepted and every starter rejected. The system `python3` is 3.9, so the script keeps `from __future__ import annotations`.
- **Accounts as built** (VCP-3): a port of `viko-prelegal`'s auth without names, address limits or the Secure cookie (the app is plain HTTP on localhost).
  - Protected feature routers go in the `protected` list in `backend/api/__init__.py`, and a test fails if an `/api` route outside health and auth lacks `get_current_user`.
  - The sign-up lock (`pg_advisory_xact_lock`) makes every sign-up wait its turn, so there is no separate handling for two sign-ups racing on one email.
  - The failed sign-in limiter reserves a slot before the Argon2 check and gives it back on success, so parallel guesses can't overshoot 10. Its state is in-process and swept once per window.
  - Signing in or up ends the browser's previous session.
- **Verifying on a fresh volume without touching yours:** run a second compose project with its own port, using an override file with `ports: !override ["127.0.0.1:8012:8000"]` and `-p <name>`, then `down --volumes` on that project only. `docker compose exec -T app python -m cli reset-password <email>` reads the two passwords from stdin when piped (with a getpass warning).
- **Frontend tests:** `next/link` drops the trailing slash outside a Next build, so tests match `href` with `/^\/login\/?$/`. There is no `user-event`; tests use `fireEvent`.
- **Port `127.0.0.1:8002`**, because 8000 is taken by `viko-prelegal` and `pm-app-1`.
- **Build order** (2026-12-18): all the exercises first (VCP-8, VCP-11, VCP-22, VCP-26), then the favourites filter (VCP-27), VCP-7, VCP-21, VCP-23, VCP-24, VCP-6 and finally VCP-10. The owner starts studying only once everything is built, so nothing waits on the features, and history and the tutor can handle every kind of exercise from the start.
- **Script cases** (VCP-8, 2026-12-18): each step of a class-based test is a line of Python, not structured `call`/`args`/`let` fields, because the tests also use operators, indexing and constants. Later script exercises use the same format (PLAN.md §4).
  - An `expected` of `null` means `None`; leaving it out means the value is not checked. A case is told apart by its keys (`_case_kind` in `services/models.py`), so a validation error is about the right kind.
  - The importer is `scripts/import_exercism.py` with `exercism_scripts.py` (tests to steps) and `exercism_fixes.py` (starters and prompts that leave out what only Exercism's test file shows). Never edit an imported exercise by hand, because a re-import replaces it. Run it with `uv run --project backend python -I scripts/import_exercism.py <clone>`; the committed files came from Exercism commit `6a37e9a`.
  - Left out: the Pascal's Triangle test that expects a `RecursionError`, because it rejects a correct loop.
- **Support types** (VCP-12, 2026-12-19): `exercises/_support/linked_list.py` and `tree.py` are sent to the sandbox with the code, so the runner image doesn't hold them. Each has `MARKER`, `NODE`, `build` and `dump`. `services/support.py` checks the values, and `frontend/src/lib/format.ts` shows them.
  - A user may uncomment the class in the starter, so the harness builds nodes of the user's own class when there is one.
  - `dump` keeps every node alive while it looks for a cycle, because Python reuses the `id` of a freed object.
  - `test_original_exercises.py` holds the number of our own exercises per pattern (`ORIGINALS`). Raise it in every batch.
  - Trees go at most 400 levels deep, because a recursive generator expression uses two of Python's 1,000 frames per level. A long line with a full tree below it is the large case that slow answers find hardest.
  - Build a class-based exercise with `new_exercise.py --class`. `generate.py` marks script lines with `check` and `raises`; the answers come from `solution.py`.
- **LLM:** LiteLLM with `model="openai/<LLM_MODEL>"`, `api_base=LLM_BASE_URL` and `api_key=LLM_API_KEY`, so any OpenAI-compatible provider works, OpenRouter included. An empty key disables the tutor only.
- **AI tutor as built** (VCP-6, 2026-12-21):
  - `services/tutor.py` holds the settings, `_complete` and the conversation; `tutor_context.py` writes the only text the LLM sees, and `python_text.py` matches `frontend/src/lib/format.ts`. The sentinel tests in `tests/unit/test_tutor_context.py` cover value and script cases for every action.
  - LiteLLM is imported inside `_complete`, because loading it takes about 7 s. `openai` is a direct dependency, because `_complete` catches its error classes (LiteLLM's inherit from them). One retry, 60 s per try.
  - Provider errors are logged by type only and turned into a 502 that names what to check (the key, the model, the rate limit), never the provider's own text, which can repeat the request. A 400 points at `LLM_MODEL`, because a model without `reasoning_effort` is the usual cause; `drop_params` was not used, because LiteLLM can't know an unlisted model behind `openai/`.
  - Each line of the results the tutor sees is cut at 2,000 characters, and all of them at 12,000.
  - Not done, on purpose: the routes in `api/exercises.py` still call `find_exercise` instead of taking `ExerciseDep`, which only the tutor routes use so far.
  - The tutor sees the latest Run or Submit's sample results, marked as older when the code has changed since. A chat goes on with a mock interview while one is in the conversation, until New conversation.
  - The drawer's open state is `localStorage["tutor-open"]`. While the drawer is focused, the Run and Submit shortcuts are off, so Ctrl+Enter in the chat box never runs the code.
  - `e2e/run.sh` exports an empty `LLM_API_KEY`, so the suite never calls a provider. The smoke test with the real key (hint, review, mock) passed on 2026-12-21.
- **Plan review** (2026-12-17): the old Phase 3 was split into a backend (VCP-4) and a UI ticket (VCP-19), and later phases were renumbered. All container settings ship with the first sandbox run. The harness stops at the first timeout, and queue time never counts toward a limit.
- **Timed test mode** (2026-12-17): its own ticket (VCP-21) after attempt history, because it needs stored results. Practice without a clock stays the default.
- **Two kinds of full solution:** **Show solution** in the workspace shows the stored `solution.py` and works without the tutor. "Ask AI for a full solution" in the tutor drawer is written by the LLM.
- **Sandbox** (VCP-5, 2026-12-18): only the `runner` compose service (`backend/runner_service/`) has the Docker socket; the app calls its two routes through `services/remote_sandbox.py`. It replaced `docker-proxy`, whose filters could not stop a caller from choosing container settings. Expected outputs never enter the sandbox, and comparison happens in the app (PLAN.md §5).
  - `runner/supervisor.py` is the container's first process, and `runner/harness.py` runs the user's code. `prctl(PR_SET_DUMPABLE, 0)` keeps same-user code out of the supervisor's files and memory. The kernel drops signals to the first process only while it has no handler for them, so never add one: the 40 s lifetime is a thread for that reason.
  - Never use `os.kill(-1, ...)` in `runner/`: the unit tests run those files directly on the Mac.
  - Containers carry a `coding-practice.owner` label. Compose, each test run and each authoring run have their own, so a cleanup never touches another's.
  - `services/compile_code.py` runs as its own process. macOS refuses its memory limit, so the sandbox suite tests that on Linux.
- **Sandbox stdin** (VCP-4): the payload goes in by attaching before the start (`create_container(stdin_open=True, tty=False)`, `attach_socket(params={"stdin": 1, "stream": 1})`, `start`, `sendall`, `shutdown(SHUT_WR)`), by the runner service. Ulimits and labels need the low-level `create_host_config` and `create_container`. Docker Desktop for Mac has no `/var/run/docker.sock` on the host, so the sandbox suite takes `DOCKER_HOST` from `docker context inspect`.
- **Run and Submit as built** (VCP-4): `sample_results` is `json`, because `jsonb` re-sorts keys and loses the argument order. A run never overwrites a draft saved after its request arrived. The harness runs the code as a registered `solution` module, because dataclasses look it up in `sys.modules`.
- **Library and workspace as built** (VCP-19, 2026-12-18):
  - Autosave is `DraftSaver` in `frontend/src/lib/autosave.ts`, a class outside React. Run and Submit go through its `judge`, which waits for a save in flight, because the server stores judged code as the draft. The arrival time of a Run is taken before the runner check, so a draft saved during a slow check is kept.
  - One `Results` component shows both a fresh result and a stored attempt, because both are the same API shape.
  - `Button` uses `aria-disabled` instead of `disabled`, so it keeps the focus while it is off. Tests check that attribute.
  - Patterns come from the `CURATED` table in `scripts/import_exercism.py`. `book-store` fits two patterns and is under `dp-1d`.
  - The images in `killer-sudoku-helper` load from assets.exercism.org. The e2e suite replaces them, so it needs no network.
- **Playwright** is pinned to 1.65.1, which uses the Chromium build already cached on this machine (1255). Raising it needs `npx playwright install chromium`. Each test signs up its own user, so tests share no state.
- **Exercise test coverage** (VCP-25, 2026-12-19): the samples must call every function the starter leaves empty, and `tests/sandbox/test_required_functions.py` checks it for every exercise, new ones included. For imported exercises, `scripts/exercism_samples.py` picks the samples and `scripts/exercism_extra_cases.py` adds our own hidden cases; never edit their JSON by hand, because a re-import overwrites it. The tests check results only, so `linked-list` also accepts a plain Python list, on purpose.
- **Original exercises** (VCP-20, 2026-12-18): the README has the workflow. The tools are the `backend/authoring/` package, one small file per job, behind `scripts/new_exercise.py` and `scripts/build_cases.py`.
  - All the author's code runs in the sandbox, `generate.py` included, with the slug as its seed. The expected values come from `solution.py`.
  - `order` is the pattern's position in the `Pattern` list (1 to 18), so originals sort by pattern ahead of the imported exercises, which start at 100.
  - Each has an easy-to-miss rule, exactly one correct answer, and a large hidden case that a slow solution times out on. Choose a size or limit that puts `brute.py` at 3 times the limit or more, because a faster machine narrows the margin. Time the usual shortcuts too, such as `sum` or `max` of a slice: they are several times faster than a loop and should be at twice the limit. `undoable-editor` stops full copies of the text by memory instead, because copying is too fast to time out; rebuilding the string on each edit passes, on purpose. Vary where the answer lies in a large case (middle, not an end), and cover many keys as well as one. For a class, mix the order of the calls, and leave room for a correct hand-written heap (under half the limit). The shape of a large case matters as much as its size: give a long answer, many overlaps or many candidates, or a quadratic answer stays fast. One run of `generate.py` may return at most 512 KB. Arguments and results nest at most 100 levels deep, the case's own wrappers included, so `delegated-hours` stops at 90. A function that changes its argument in place is tested with scripts, like `queue-late-arrivals`.
  - Constraints are shown as plain text, so they hold no backticks.
  - The catalog requires 8 hidden cases when `source` is null, so `write_exercise` in the tests has a source by default.
  - Results of one run share 512 KB, so large cases should not return large values.
- **Interview favourites** (VCP-27, 2026-12-20): one list of slugs in `exercises/favourites.json`, not a field of `exercise.json`, because a re-import of the Exercism exercises would lose it. `services/favourites.py` checks it at startup. The API returns `favourite`, and the browser does the filtering, as for the other filters.
- **Attempt history as built** (VCP-7, 2026-12-20):
  - The streak's days are worked out in Python (`services/progress.py`), not SQL, so a zone that Python accepts can't be unknown to PostgreSQL. `tzdata` is a dependency for the same reason: the zones don't depend on the image.
  - `useAttempts` ties the later pages to the first one, so a refresh or a new filter drops them. `useUrlFilters` keeps filters in the URL for the library and `/submissions/`, and remembers the last ones in `localStorage` (`library-filters`, `submissions-filters`). A link with filters wins and is not remembered until one is changed. The header link no longer resets them, so Clear filters always shows while one is on.
  - The load and compare dialogs belong to the workspace, not the tab, so the Run and Submit shortcuts are off while one is open.
  - In the library, the solved counts follow the Interview favourites switch, but no other filter.
- **Timed tests as built** (VCP-21, 2026-12-20):
  - Reading a test never closes it. A submit that arrived in time may still be with the judge when the limit passes, so an overdue row stays open until the next test starts, and then ends at its deadline.
  - The answer to the submit that solves a test carries `timedSeconds`. It is null whenever an attempt is read.
  - `useTimedTest` keeps the deadline on the browser's clock, worked out from `remainingMs`. Show solution stays hidden until the first answer, so it never flashes up during a test.
  - The solution route and the Attempts tab still work during a test: hiding Show solution is there to help the owner, not to stop them.
- **Solution explanations** (VCP-23, 2026-12-20): `explanation.md` in each exercise folder, with six fixed headings that `services/explanation.py` checks. All 198 have one, and the app refuses to start without it. `import_exercism.py` replaces a whole folder, so it carries the file over; a newly imported exercise needs one written by hand. Some imported solutions have weak points, which the explanation names: `killer-sudoku-helper` is wrong for `combinations(3, 2, [])` and allows digits above 9, and `connect` and `go-counting` are exponential. The solutions stay as Exercism wrote them.
- **Essentials course as built** (VCP-24, 2026-12-21): the owner agreed the 53 exercises. `exercises/course.json` lists the chapters, and `exercises/_lessons/<pattern>.md` holds each lesson with four fixed sections (When to use it, How to spot it, Template, Common mistakes). `services/course.py` checks both at startup, and `services/sections.py` is the section check it shares with `explanation.md`. Progress comes from `attempts.statuses`, so nothing is stored. The lesson templates were run against small checks before committing; keep them runnable when editing a lesson.
- **Final checks** (VCP-10, 2026-12-21): `e2e/accounts.spec.ts` uses Playwright's own `test`, because the shared fixture signs up first. The sign-up-closed and runner-down scenarios answer `/api/auth/status` and `/api/runner/status` with `page.route`, because the e2e stack keeps sign-up open and other tests need the runner. Wait for a form's heading before typing after a client-side navigation, because the login and sign-up forms both have an Email field. Next's route announcer also has the `alert` role, so match messages by text.
- **Licence** (2026-12-21): the repository is public, so the project is MIT (`LICENSE`). The Exercism exercises keep `exercises/LICENSE-exercism`.
- **Resizable and responsive UI** (2026-12-22): `components/resizable.tsx` wraps `react-resizable-panels`. The library writes its layout inline, so `globals.css` needs `!important` to show one pane at a time below 1024 px. Keep one set of elements for every width (`fold-menu.tsx` does the same for menus): a second copy for phones would lose the undo history and break the tests, which find buttons by name.
  - Use the colour variables (`bg-surface`, `text-on-accent`, `text-good`), never `bg-white` or `text-white`, or dark mode breaks. Code colours are in `code-theme.ts`.
  - Fields are 16 px on touch screens, because iOS zooms in on smaller ones. jsdom needs the `ResizeObserver` stub in `vitest.setup.ts`.
  - The e2e layout tests turn the tutor on with `page.route`, so no provider is called.
- **Dry runs** (2026-12-22): `_authoring/dry_run.py` draws with `draw` (`backend/authoring/drawing.py`), which `dry_runs.py` puts in front of it together with `solution.py`, so nothing is imported. A section with pictures takes the `code` that leads to them, copied from `solution.py` (`draw.block("while x:")` copies a whole statement, and `...` on its own line leaves lines out). The owner wants each piece of code shown once, so put every round of a loop in one section. Write for somebody who is not senior: `draw.idea` opens with the trick and explains each term (set, stack, remainder), the steps say why as well as what, `draw.cost` explains the time and space complexity, and `draw.remember` closes. The builder requires all three. `diagrams.py` draws with lines: `draw_tree`, `draw_graph` (nodes and edges), `draw_branches` (tries) and `draw_choices` (the tries of a backtracking search). Never draw in the order of a set of strings, because it changes from run to run. `trace` and `play` (`tracing.py`) run the real solution and note its variables at chosen lines, so draw from those instead of working the steps out again. After changing one, or the samples, run `uv run --project backend python scripts/build_dry_runs.py <slug>`. The app refuses to start without the file (`build_dry_runs.py` loads the catalog without them), so a new exercise needs one. The check covers the final answer, not the words or the colours, so look at the drawings too (`e2e/screenshots/<slug>-dry-run-<n>.png`).
- **Migration names:** pass constraint names through `op.f()`, or the naming convention adds its `ck_<table>_` prefix twice. `alembic check` does not notice, so the tests compare the exact name.
- **Known limits of the sandbox** (VCP-4 and VCP-5):
  - User code can answer its own cases on fd 3, and a thread it leaves running can read a later case's arguments. It gains nothing without the expected outputs; closing it would need a process per case. Script lines such as `point == Point(2, 0)` do hold the answer (VCP-8), because only the user's class can compare them.
  - Over 40 requests waiting at once would also hold up the status check. One owner never gets there.
  - A syntax-error attempt whose only fault was a NUL character shows no error message in the history, because NUL is stored as U+FFFD.
  - Not planned: ruff's `D` rules, and ruff and mypy on `runner/`; both are a repo-wide change of their own.
  - Kept on purpose: a broken pipe while sending the payload is a 503, because the harness reads all its input before any user code runs.

@PLAN.md
