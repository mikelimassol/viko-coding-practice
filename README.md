# viko-coding-practice

A local-first Python coding interview practice app. Pick one of 198 problems, write Python in the browser, run the samples, and submit against hidden tests that run in a locked-down Docker container. Every attempt is kept, a timed test checks you can solve a problem on your own, the essentials course walks through the main patterns with a short lesson each, and an optional AI tutor helps without giving the answer away.

## Running it

You need Docker (Docker Desktop on a Mac or Windows).

1. Copy `.env.example` to `.env` and set `POSTGRES_PASSWORD` to a random value without `@ : / % # ?`, for example `openssl rand -hex 16`.
2. Start the app. The script builds the code runner image and the app, then waits until they are healthy.

   ```bash
   scripts/start-mac.sh
   ```

   On Linux use `scripts/start-linux.sh`, and on Windows `scripts/start-windows.ps1`.
3. Open http://localhost:8002 and create your account.

Stop it with `scripts/stop-mac.sh` (or the Linux and Windows versions). Your data stays in the `practice_pgdata` Docker volume until you delete that volume yourself.

## Accounts

The app is for one person. Sign-up closes once the first account exists; set `ALLOW_SIGNUP=true` in `.env` and start again to allow more. If you forget your password, set a new one from a terminal while the app is running:

```bash
docker compose exec app python -m cli reset-password you@example.com
```

It asks for the new password twice and signs you out everywhere.

## Checks

Backend, from `backend/` (the integration and sandbox suites need Docker):

```bash
uv run --locked ruff check . && uv run --locked ruff format --check . && uv run --locked mypy
```

```bash
uv run --locked pytest -m "not integration and not sandbox"
```

```bash
uv run --locked pytest -m integration
```

```bash
uv run --locked pytest -m sandbox
```

Frontend, from `frontend/`: `npm run lint`, `npm run test` and `npm run build`.

End to end, from the repository root, after `npm ci` in `e2e/`. It starts its own copy of the app on port 8012 and removes it afterwards:

```bash
e2e/run.sh
```

## The AI tutor

The workspace's AI tutor gives hints, reviews your code, holds a mock interview and, when you ask, writes a full solution. It works with any OpenAI-compatible API. To turn it on, set these in `.env` and run the start script again:

```dotenv
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-6-luna
LLM_API_KEY=<your key>
```

For OpenRouter, use `LLM_BASE_URL=https://openrouter.ai/api/v1` and a model such as `openai/gpt-6-luna`. Without a key, the AI tutor button is greyed out and the rest of the app works as usual. The tutor sees the problem, your code and your last sample results, never the hidden tests or the reference solution.

## Adding an exercise

Needs Docker, [uv](https://docs.astral.sh/uv/) and the runner image, which the start script builds. Run the commands from the repository root.

1. Create the folder. The pattern is one of those listed in `PLAN.md` §4.

   ```bash
   uv run --locked --project backend python scripts/new_exercise.py top-k-tags --pattern heaps
   ```

   Add `--class` if the user writes a class instead of a function, and `--support linked_list` or `--support tree` if the exercise uses linked lists or trees.

2. Fill in the files in `exercises/<slug>/`:

   | File | What to write |
   |---|---|
   | `exercise.json` | Title, difficulty, topics, constraints, time limit, and two examples that show the samples |
   | `prompt.md` | A story of your own, the task, and how ties are settled. Don't name the technique |
   | `starter.py` | The function signature, or the class with its empty methods. Keep the commented `ListNode` or `TreeNode` |
   | `solution.py` | The fast solution, with its complexity in a comment |
   | `explanation.md` | How the solution works, shown with it. It has six sections, always the same, and the template has their headings |
   | `_authoring/brute.py` | A slow solution that is obviously correct |
   | `_authoring/generate.py` | The inputs: two `samples`, `small` edge and random cases, and `large` cases that are too slow for `brute.py` |

   `generate.py` returns a dictionary of arguments for each case. Some values have a special form:

   | To write | Use |
   |---|---|
   | A linked list, or one whose last node points back to position 1 | `{"$list": [1, 2, 3]}`, `{"$list": [1, 2, 3], "$cycleAt": 1}` |
   | A tree in level order, with `None` for a missing child | `{"$tree": [1, None, 2]}` |
   | A test of a class, as lines of Python | `{"script": ["s = Stack()", "s.push(1)", {"check": "s.pop()"}, {"raises": "s.pop()"}]}` |

   In a script, `check` also compares the line's value, and `raises` compares the exception and its message, so give the message in the prompt. Examples show a list as `1 → 2 → 3` (a single node as `1 → None`), and a tree as `tree [1, None, 2]`.

3. Build the cases. Until this and the next step are done, the app and the full test suite refuse to start because the folder is incomplete. This runs everything in the sandbox and writes `samples.json` and `hidden.json` only if every check passes. Add `--dry-run` to check without writing.

   ```bash
   uv run --locked --project backend python scripts/build_cases.py top-k-tags
   ```

   Keep each large case well under 512 KB, inputs and results included. The script checks that both solutions agree on the samples and small cases, that `brute.py` times out on every large case, and that `solution.py` takes at most a fifth of the time limit. The samples must call every function you ask for, which the next step checks.

4. Draw the dry runs: what the solution does with each sample, step by step, shown after **Show solution**. Write `_authoring/dry_run.py` with a function `dry_run` that takes a sample's arguments and returns `(answer, sections)`. The simplest way is to look at a similar exercise. `draw` (`backend/authoring/drawing.py`) makes the pictures, `draw_tree`, `draw_graph`, `draw_branches` and `draw_choices` (`diagrams.py`) those with lines, and `trace` and `play` (`tracing.py`) run the real solution and note its variables. Then build `dry_run.json`:

   ```bash
   uv run --locked --project backend python scripts/build_dry_runs.py top-k-tags
   ```

   Nothing is written unless every dry run reaches the expected answer. Build it again whenever the solution or the samples change.

5. Test it in the sandbox and in the browser:

   ```bash
   (cd backend && uv run --locked pytest -m sandbox -k top-k-tags)
   ```

   ```bash
   e2e/run.sh exercise-pages --grep top-k-tags
   ```

6. Run the start script again to see the exercise, because the app's image holds a copy of them.

## Licence

The project is under the MIT licence in [`LICENSE`](LICENSE). The exercises imported from [Exercism](https://github.com/exercism/python) keep their own MIT licence, in [`exercises/LICENSE-exercism`](exercises/LICENSE-exercism), and each one names its source under the prompt.
