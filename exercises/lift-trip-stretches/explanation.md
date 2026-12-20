## Idea

Keep track of which floor the lift is on. A stretch that ends now and gains `target` floors must have started on floor `current - target`. So count how often the lift has started a trip from each floor, and look that number up.

## How the code works

1. `floor` is the current height, counted from the beginning. `start` is the height before the current trip.
2. After each trip, add the number of earlier starts on floor `floor - target`.
3. Only then count the start of the current trip. So a stretch of a single trip isn't included.

## Why it is correct

A stretch from trip `i` to trip `j` gains the height after `j` minus the height before `i`. For a fixed end, the stretches with the right gain are exactly those whose start height is `floor - target`. `starts` holds all the starts before the current trip, so each stretch with at least two trips is counted once, at its last trip.

## Complexity

- **Time:** O(n), with one lookup and one update per trip.
- **Space:** O(n), because the lift may start from a different floor each time.

## Edge cases and easy mistakes

- **At least two trips:** counting the current start before the lookup would include single trips.
- **A sliding window doesn't work**, because trips down make the total smaller. Growing the window doesn't always raise the sum.
- **A target of 0** is nothing special: it looks for earlier starts on the current floor.
- `starts.get` doesn't create empty entries. `starts[...]` on a `defaultdict` would, and waste memory.

## Other approaches

- **A list of running totals and two loops:** O(n²). Good for checking small cases.
- **A sliding window** is right, and needs no dictionary, when all the numbers are positive.
