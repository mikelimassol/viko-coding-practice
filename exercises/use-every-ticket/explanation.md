## Idea

Just travel on, always to the first city in the alphabet, until you get stuck. The place where you are stuck must be the end of the trip. Then go back to the last city with an unused ticket, and fit in another round there. This is Hierholzer's algorithm.

## How the code works

1. `unused` lists the destinations of each city in reverse order, so that `pop()` gives the first in the alphabet.
2. `waiting` is the way so far. If the city on top has a ticket left, travel on.
3. If not, the city is final, and moves to `trip`.
4. At the end, `trip` is turned round, because it was built from the back.
5. If its journeys aren't exactly the tickets, there is no such trip.

## Why it is correct

A city is moved to `trip` only when it has no tickets left. Everything after it is in `trip` already, so it is right to put it in front. A side trip that begins at a city further back is fitted in at that point, and so every ticket is used.

Always trying the smallest city first gives the first trip in the alphabet. A dead end is only moved to the back if it can't be anywhere else.

## Complexity

- **Time:** O(n log n) for sorting n tickets.
- **Space:** O(n).

## Edge cases and easy mistakes

- **The greedy way alone** gets stuck: the first city in the alphabet may be a dead end that has to come last.
- **No possible trip:** tickets that can't be reached are missing from the result, and with several dead ends, the journeys don't fit together. The comparison finds both.
- **The same ticket twice** must be used twice, so compare with `Counter` and not with sets.
- **No tickets:** the trip is only `start`.

## Other approaches

- **Recursion:** the same algorithm in a few lines, but long trips go beyond Python's limit.
- **Backtracking:** try the destinations in order, and take a step back when stuck. Easy to see that it is right, but exponential in bad cases.
- **Count tickets in and out of each city first:** tells at once whether a trip can exist, together with a check that everything is connected.
