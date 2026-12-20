# viko-coding-practice

A local-first Python coding interview practice app.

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
   | `explanation.md` | How the solution works, shown with it. It has six sections, always the same: copy the headings from another exercise |
   | `_authoring/brute.py` | A slow solution that is obviously correct |
   | `_authoring/generate.py` | The inputs: two `samples`, `small` edge and random cases, and `large` cases that are too slow for `brute.py` |

   `generate.py` returns a dictionary of arguments for each case. Some values have a special form:

   | To write | Use |
   |---|---|
   | A linked list, or one whose last node points back to position 1 | `{"$list": [1, 2, 3]}`, `{"$list": [1, 2, 3], "$cycleAt": 1}` |
   | A tree in level order, with `None` for a missing child | `{"$tree": [1, None, 2]}` |
   | A test of a class, as lines of Python | `{"script": ["s = Stack()", "s.push(1)", {"check": "s.pop()"}, {"raises": "s.pop()"}]}` |

   In a script, `check` also compares the line's value, and `raises` compares the exception and its message, so give the message in the prompt. Examples show a list as `1 → 2 → 3` (a single node as `1 → None`), and a tree as `tree [1, None, 2]`.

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
