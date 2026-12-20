## Idea

The free places are at the end of the queue, so fill it from the back. The person with the highest group number goes to the last place, then the next highest, and so on. Working backwards means nobody who still has to be moved is overwritten.

## How the code works

1. `place` is the next position to fill, starting at the very end.
2. `waiting` points to the last person who was already in the queue, and `arriving` to the last late arrival.
3. Each round compares the two groups. The person with the higher group goes to `place`, and that pointer moves back.
4. For the same group, the late arrival is placed first. As the queue fills from the back, they end up behind those already waiting.
5. The loop ends as soon as every late arrival has a place.

## Why it is correct

Both lists are sorted, so the highest group that is left is always at one of the two pointers. Placing it at the back keeps the filled part sorted.

Nothing is lost, because `place` is always `waiting + arriving + 1`. While late arrivals remain, that is ahead of `waiting`, so the position being written holds either `None` or someone who has already been moved.

## Complexity

- **Time:** O(n) for a queue of n places, the free ones included.
- **Space:** O(1), with no copy.

## Edge cases and easy mistakes

- **Equal groups:** using `>=` instead of `>` would put late arrivals in front of people who were already waiting.
- **Everyone in the queue is later than the late arrivals:** `waiting` reaches -1, and the check `waiting >= 0` stops Python from silently reading the last item with a negative index.
- **No late arrivals:** the loop doesn't run. The people left in front are already in the right places.
- `queue = sorted(...)` only changes the local name. The caller's list stays as it was.

## Other approaches

- **Copy and merge from the front:** simple, but needs O(n) extra space for the copy.
- **Fill the free places, then `queue.sort(key=...)`:** Python's sort is stable, so with the late arrivals at the end the order comes out right. It is short and fast in practice, but it misses the point of the exercise and may use O(n) extra space.
- **`queue.insert` for each person:** every insert moves the rest of the list, which gives O(n²).
