# viko-coding-practice

A local-first Python coding interview practice app.

## Adding an exercise

Needs Docker, [uv](https://docs.astral.sh/uv/) and the runner image, which the start script builds. Run the commands from the repository root.

1. Create the folder. The pattern is one of those listed in `PLAN.md` §4.

   ```bash
   uv run --locked --project backend python scripts/new_exercise.py top-k-tags --pattern heaps
   ```

2. Fill in the files in `exercises/<slug>/`:

   | File | What to write |
   |---|---|
   | `exercise.json` | Title, difficulty, topics, constraints, time limit, and two examples that match the samples |
   | `prompt.md` | A story of your own, the task, and how ties are settled. Don't name the technique |
   | `starter.py` | The function signature |
   | `solution.py` | The fast solution, with its complexity in a comment |
   | `_authoring/brute.py` | A slow solution that is obviously correct |
   | `_authoring/generate.py` | The inputs: two `samples`, `small` edge and random cases, and `large` cases that are too slow for `brute.py` |

3. Build the cases. Until you do, the app and the full test suite refuse to start because the folder is incomplete. This runs everything in the sandbox and writes `samples.json` and `hidden.json` only if every check passes. Add `--dry-run` to check without writing.

   ```bash
   uv run --locked --project backend python scripts/build_cases.py top-k-tags
   ```

   Keep each large case well under 512 KB, inputs and results included. The script checks that both solutions agree on the samples and small cases, that `brute.py` times out on every large case, and that `solution.py` takes at most a fifth of the time limit. The samples must call every function you ask for, which the next step checks.

4. Test it in the sandbox and in the browser:

   ```bash
   (cd backend && uv run --locked pytest -m sandbox -k top-k-tags)
   ```

   ```bash
   e2e/run.sh exercise-pages --grep top-k-tags
   ```

5. Run the start script again to see the exercise, because the app's image holds a copy of them.
