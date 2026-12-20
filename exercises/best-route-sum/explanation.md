## Idea

Every route has one highest station, where it turns from going up to going down. So for each station, work out the best route that has its highest point there. For that you need the best way down on each side, which a recursive function can return.

## How the code works

1. `best_way_down` returns the highest profit of a way that starts at a station and only goes down.
2. It first asks both children. `ways` has the result for each child that exists.
3. A route with its highest point here takes the better side or both sides. `max(max(ways), sum(ways))` covers both, and the result is compared with `best`.
4. For the station above, only one side can be used, or none if both would lose money. So it returns the value plus `max([0, *ways])`.

## Why it is correct

A route can't visit a station twice, so from its highest station it goes down at most once on each side. Both parts are ways straight down, and the function finds the best of each. Every route is considered at exactly one station, so the best one isn't missed.

The two results are different on purpose. A route that uses both sides is complete, and can't be extended upwards.

## Complexity

- **Time:** O(n), with each station visited once.
- **Space:** O(d) for a tree of depth d, because of the nested calls.

## Edge cases and easy mistakes

- **At least two stations:** a route is only counted if there is a child. With the usual `max(0, way)` on both sides, a single station would count as a route.
- **Only losses:** `best` starts as `None` and not as 0, because the best route may have a negative profit.
- **`sum(ways)` alone** would force both sides to be used, even if one loses money.
- **Fewer than two stations** give `None`.

## Other approaches

- **Return both values** from the function, instead of changing `best` from inside. No `nonlocal`, but a little more to put together.
- **Your own stack** for very deep trees, going through the stations from the bottom up.
- **Start at every station** and search the whole network: O(n²).
