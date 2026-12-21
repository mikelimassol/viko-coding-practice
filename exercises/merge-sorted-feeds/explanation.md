## Idea

The next post of the joined list is always the first one of some feed. Keep the first post of each feed in a heap, take the smallest, and replace it with the next post of the same feed.

## How the code works

1. `upcoming` holds `(value, number of the feed, node)` for every feed that isn't empty.
2. The smallest entry is at the top.
3. If its value differs from the last post in the result, it is added as a new node.
4. If the feed goes on, `heapreplace` swaps the entry for the next post in one step. Otherwise the entry is removed.
5. `front` is an extra node, so the first post is no special case.

## Why it is correct

Each feed is sorted, so its first remaining post is its smallest. The smallest of all the first posts is therefore the smallest of all that are left. The posts come out in order, so equal numbers come one after another, and comparing with the last one is enough to skip repeats.

## Complexity

- **Time:** O(n log k) for n posts in k feeds, since every post goes through a heap with at most k entries.
- **Space:** O(k) besides the result.

## Edge cases and easy mistakes

- **Equal values:** Python would compare the next part of the tuple. Without the number of the feed, that would be the nodes, which can't be compared, and you get a `TypeError`.
- **Repeats** may come from different feeds or from the same one. Both are handled.
- **The first post** has nothing to be compared with, hence `last is front`.
- **Empty feeds** are left out from the start. If all are empty, the result is `None`.

## Other approaches

- **Merge in pairs:** join feeds 1 and 2, 3 and 4, and so on, until one is left. Also O(n log k), without a heap.
- **`heapq.merge`** does the same for ordinary sequences.
- **Collect everything and sort:** O(n log n) and very short. It doesn't use that the feeds are sorted.
- **Compare all the first posts each time:** O(n · k), fine for a handful of feeds.
