## Idea

An item is either a value or another list. Values go straight into the result. For a list, ask the same function to flatten it, and add what comes back.

## How the code works

1. `is_iterable` tries to call `iter` on the item. If that fails, it is a single value.
2. Strings and bytes can be looped over too, but count as values here.
3. A list is flattened by a recursive call, and the result is added to `flattened`.
4. `None` is dropped. Everything else is appended.

## Why it is correct

A list without lists inside is handled correctly by the loop alone. A deeper list is turned into a flat one by the recursive call, and it is added at the place where it stood. So the order is kept at every depth.

## Complexity

- **Time:** O(n · d) for n values in lists nested d deep, because a value is copied once on each level.
- **Space:** O(n) for the result, plus the d calls waiting for each other.

## Edge cases and easy mistakes

- **Strings:** without the special case, `"a"` contains `"a"`, which contains `"a"`, and the recursion never ends.
- **`None` is dropped, but `0`, `""` and `False` aren't.** Checking `if item` would lose them too.
- **Empty lists** disappear, at any depth.
- Python stops at about 1,000 nested calls, so extremely deep lists raise a `RecursionError`.

## Other approaches

- **A generator with `yield from`:** shorter, and it builds no lists in between.
- **Your own stack:** push the items in reverse order, take one off, and push the contents if it is a list. O(n), with no limit on the depth.
- `isinstance(item, list)` is clearer than trying `iter`, if only lists can appear.
