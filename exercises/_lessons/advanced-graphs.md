## When to use it

When the connections have weights: travel times, cable costs, ticket prices. Plain breadth-first search counts steps, not cost. Dijkstra's algorithm finds the cheapest route from one start when no weight is negative, and a minimum spanning tree connects everything at the lowest total cost.

## How to spot it

- "Shortest time", "cheapest route", "lowest total cost to connect".
- Edges given as `(from, to, weight)`.
- A limit on the number of stops, which changes the problem (relax the edges a fixed number of times instead).

## Template

```python
import heapq

def cheapest_from(graph, start):  # graph: node -> list of (neighbour, weight)
    best = {start: 0}
    heap = [(0, start)]
    while heap:
        cost, node = heapq.heappop(heap)
        if cost > best[node]:
            continue  # an old, more expensive entry
        for neighbour, weight in graph.get(node, []):
            new_cost = cost + weight
            if new_cost < best.get(neighbour, float("inf")):
                best[neighbour] = new_cost
                heapq.heappush(heap, (new_cost, neighbour))
    return best
```

For a minimum spanning tree, sort the edges by weight and add each one that joins two separate groups, tracking groups with a union-find.

## Common mistakes

- Not skipping stale heap entries, which makes the search much slower.
- Using Dijkstra with negative weights.
- Stopping at the first time a node is pushed rather than when it is popped.
- Forgetting nodes that can't be reached at all, which the task usually wants reported.
