## Idea

Two tasks have to be fast: finding a session by user, and knowing which one was used least recently. A dictionary does the first. A doubly linked list in order of use does the second, because a node can be moved to the end without searching.

## How the code works

1. `_entries` maps each user to their entry in the list.
2. The entries form a ring. `_ends` is an extra entry that marks where the ring closes: after it comes the oldest, and before it the newest.
3. `get` takes the entry out of the ring and puts it back as the newest.
4. `put` first removes an old session of the same user. If the user is new and the cache is full, it removes the oldest entry and remembers whose it was. Then it adds the new entry.
5. `end` removes an entry from both the dictionary and the ring.

## Why it is correct

Every use moves an entry to the newest place, and nothing else changes the order. So the ring is always sorted by the time of the last use, and the entry after `_ends` is the right one to remove. The dictionary and the ring are always changed together, so they hold the same users.

## Complexity

- **Time:** O(1) for every method.
- **Space:** O(c) for a capacity of c.

## Edge cases and easy mistakes

- **Replacing the session of a known user** never removes anybody else, even when the cache is full.
- **`get` counts as a use.** Forgetting to move the entry is the most common mistake.
- **`get` for a missing user** changes nothing.
- The entry has to store the user, or the dictionary entry can't be deleted when the oldest one goes.
- Thanks to the extra entry, the ring is never empty, and no link is ever `None`.

## Other approaches

- **`OrderedDict`** with `move_to_end` and `popitem(last=False)`: a few lines, and the best choice in real code. Know how it works inside, because that is what interviewers ask.
- **A normal `dict`:** delete and add again to move a user to the end. `next(iter(d))` is the oldest. This is correct, but finding the first key can get slow after many deletions.
- **Store the time of each use** and search for the oldest: O(n) for each removal.
