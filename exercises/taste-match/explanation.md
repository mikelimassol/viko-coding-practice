## Idea

Both lists are sorted by film, so walk through them together, as in a merge. When the two films are the same, multiply the ratings. When they differ, the smaller film can't appear later in the other list, so skip it.

## How the code works

1. `i` and `j` point to the current rating in each list.
2. If both point to the same film, add the product to `total`. The first shared film turns `None` into a number through `(total or 0)`.
3. Move the pointer with the smaller film. For equal films, both conditions are true, so both pointers move.
4. Stop when one list ends, because no more shared films are possible.

## Why it is correct

Suppose `first` is at film 5 and `second` is at film 8. Everything after 8 in `second` is larger still, and everything before it has already been handled, so film 5 isn't in `second`. Skipping it is safe. Every shared film is reached by both pointers at the same time, because neither can pass it before the other arrives.

## Complexity

- **Time:** O(a + b) for lists of lengths a and b.
- **Space:** O(1).

The million films don't matter: only the stored ratings are read.

## Edge cases and easy mistakes

- **No shared film** gives `None`, while shared films whose products add up to 0 give `0`. Returning `total or None` would mix up the two.
- `(total or 0)` is safe here, because both `None` and `0` should count as 0 when adding.
- A rating of 0 stars still makes the film a shared one.
- An empty list gives `None`.

## Other approaches

- **Dictionary:** put one list into a dictionary and look up the films of the other. This is also O(a + b), and works for unsorted lists, but needs O(a) space.
- **Binary search:** if one list is much shorter, look up each of its films in the longer one. That is O(a log b), which is better when a is tiny.
- **Full arrays with a million entries** would be mostly zeros. Storing only the values that exist is the idea behind sparse vectors.
