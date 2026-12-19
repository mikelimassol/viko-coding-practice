A travel website finds cheap trips that are made up of several flights. But nobody wants to change planes all day, so customers can say how many stops they accept.

## Your task

Each flight `[a, b, price]` goes from city `a` to city `b`, in this direction only. Find the **cheapest trip** from `start` to `goal` with **at most `max_stops` stops on the way**, and return `[price, flights]`: what it costs, and how many flights it has.

- A stop is a city **between** the first and the last one. So a direct flight has no stops, and a trip with one stop has two flights.
- If several trips are the cheapest, choose one with the **fewest flights**.
- If `start` and `goal` are the same city, no flight is needed, and the result is `[0, 0]`.
- If there is no such trip, return `None`.
- There may be several flights between the same two cities. A city may have no flights at all.
