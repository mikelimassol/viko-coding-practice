## When to use it

When you must list every arrangement, or find one, that obeys some rules: build a candidate one choice at a time, and undo the last choice as soon as the rules can't be met. The search is exponential in the worst case, so the skill is in cutting branches early.

## How to spot it

- "All combinations", "all orderings", "every way to place".
- Small inputs (often under 20 items), which hint that exponential time is expected.
- Each step is a choice from a few options, and some partial choices can already be ruled out.

## Template

```python
def combinations_to_total(items, total):
    answers, chosen = [], []

    def explore(start, remaining):
        if remaining == 0:
            answers.append(chosen.copy())
            return
        for index in range(start, len(items)):
            if items[index] > remaining:
                break  # items are sorted, so the rest are too big too
            chosen.append(items[index])
            explore(index, remaining - items[index])  # index, not index + 1: reuse allowed
            chosen.pop()

    items.sort()
    explore(0, total)
    return answers
```

## Common mistakes

- Appending `chosen` itself instead of a copy, so every answer ends up the same.
- Forgetting to undo the choice (`pop`, unmark) after the recursive call.
- Producing the same combination in different orders: pass a start index so choices only move forward.
- Checking the rules only at the end, when they could have pruned the branch much earlier.
