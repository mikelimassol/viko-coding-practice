## Idea

Go through the trips by their number of flights. If you know the cheapest price to each city with at most `n` flights, one look at all the flights gives the prices with at most `n + 1`. This is the Bellman-Ford algorithm, stopped early.

## How the code works

1. `prices` starts with only the first city, at a price of 0.
2. There are `max_stops + 1` rounds, because that is how many flights are allowed.
3. In every round, each flight from a city that has been reached is tried. New prices go into a copy.
4. After the round, the price of the goal is compared. It replaces the best only if it is really cheaper.

## Why it is correct

After round `n`, `prices` has the cheapest price to each city with at most `n` flights. The last flight of such a trip starts in a city that was reached with one flight fewer, and that price is known from the round before.

A lower price that first appears in round `n` needs exactly `n` flights. So `count` is right, and on a tie the smaller number stays.

## Complexity

- **Time:** O(s · f) for s allowed stops and f flights.
- **Space:** O(c) for c cities.

## Edge cases and easy mistakes

- **The copy is needed.** Writing into `prices` directly could use two flights in the same round.
- **Stops and flights** differ by one.
- **Start and goal are the same:** `[0, 0]`.
- **The usual Dijkstra** that closes each city after its first visit is wrong here: a more expensive way with fewer flights may still be needed.

## Other approaches

- **Dijkstra with the number of flights as part of the state:** a heap with `(price, flights, city)`. Skip a city if it was already reached with as few flights. Fast if only a small part of the network matters.
- **Breadth-first search by rounds**, only with the cities whose price has changed: the same idea with less work.
- **Stop when nothing changes:** a simple addition that ends early for large limits.
