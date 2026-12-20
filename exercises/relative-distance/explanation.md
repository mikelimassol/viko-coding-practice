## Idea

Turn the family tree into a network in which parents and children, and also brothers and sisters, are direct neighbours. Then the degree of separation is the length of the shortest way, which a breadth-first search finds.

## How the code works

1. The constructor connects each parent with each child, in both directions.
2. `combinations(children, 2)` gives every pair of children, who are connected as well.
3. `degree_of_separation` first checks that both people are known.
4. The queue holds people with their distance from the first person. Everybody new is added with a distance of one more.
5. When the second person is taken from the queue, their distance is the answer.

## Why it is correct

The queue gives out people in order of their distance: first everybody at 1, then everybody at 2, and so on. So the first time that a person is reached is over a shortest way. `visited` makes sure that nobody is added twice.

## Complexity

- **Time:** O(p + c) for p people and c connections. Brothers and sisters give up to k² connections for a family with k children.
- **Space:** O(p + c).

## Edge cases and easy mistakes

- **The error messages differ** for the first person, the second person and no connection.
- **The same person twice** has a distance of 0.
- **Use `get` or `in`** for lookups: `neighbors[name]` would add an unknown person to the `defaultdict`.
- **`list.pop(0)`** instead of `popleft` makes each step O(n).

## Other approaches

- **Search from both ends at once:** fewer people are visited in large families. It takes more care to get right.
- **Without connections between brothers and sisters**, they would be two steps apart, over their parent. The rules here count them as one.
- **Depth-first search** doesn't find the shortest way, unless it tries all of them.
