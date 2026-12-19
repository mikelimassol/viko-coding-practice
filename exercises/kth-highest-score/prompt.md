During a games tournament, a screen shows the score that a player has to reach for a prize. There are prizes for the `k` highest scores, and players with the same score share a prize.

## Your task

Write the class `KthHighestScore`. `KthHighestScore(k)` starts without any scores.

| Method | What it does |
|---|---|
| `add(score)` | Records a new score, and returns the **`k`-th highest different score** so far |

- A score that was reached several times counts **once**.
- As long as there are fewer than `k` different scores, `add` returns `None`.
