## Idea

Only the `k` highest different scores matter. Keep them in a heap with the lowest on top. That one is the answer, and it is also the one that has to go when a better score arrives.

## How the code works

1. `_highest` is the heap, and `_known` is the set of the scores in it.
2. A score that is already there changes nothing.
3. As long as there are fewer than `k`, every new score is added.
4. After that, only a score higher than the lowest gets in. `heappushpop` adds it and removes the lowest in one step, and the removed one leaves the set too.
5. The answer is the top of the heap, or `None` while there aren't enough.

## Why it is correct

The heap always holds the `k` highest different scores so far. A lower score can't be among them, and because scores only get added, it never will be. A higher one pushes out exactly the lowest. With `k` scores in the heap, the lowest is the `k`-th highest of all.

## Complexity

- **Time:** O(log k) for each score.
- **Space:** O(k), however many scores come in.

## Edge cases and easy mistakes

- **The same score twice** counts once. Without the set, the heap would hold it twice and the answer would be too high.
- **A score that was pushed out or ignored** isn't in the set. If it comes again, it is still too low, so nothing happens.
- **A heap with the highest on top** is the wrong way round: the `k`-th highest is then hard to reach.

## Other approaches

- **A sorted list** with `bisect.insort`: easy to read, and O(k) per score because entries have to move. Fine for a small `k`.
- **Sort all the different scores at each call:** O(n log n) each time, too slow for many scores.
- **Quickselect** finds the `k`-th highest in O(n) on average, if all the scores are known at once.
