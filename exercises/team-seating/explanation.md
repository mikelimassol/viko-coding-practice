## Idea

Fill the row from one end to the other. After each person, only those who may sit next to them can follow. A row that can't go on is given up at once.

## How the code works

1. `neighbours` lists for each person who may sit next to them, in alphabetical order.
2. `seat` puts a person into the row. If it is full, it is stored, but only if its first name comes before its last.
3. Otherwise every possible neighbour who doesn't have a seat yet is tried.
4. After that, the person gets up again.
5. The search starts once with each person.

## Why it is correct

Every allowed seating is a list in which neighbours get along, and the function builds all of these lists, each once. A seating and its mirror image are both built. Exactly one of them begins with the smaller name, so the comparison keeps one of the two.

People and neighbours are sorted, so the seatings come out in alphabetical order.

## Complexity

- **Time:** O(n!) at worst for n people. Every pair that is kept apart makes it less.
- **Space:** O(n²) for the neighbours, besides the result.

## Edge cases and easy mistakes

- **One person:** the first and the last name are the same, so it must be `<=`.
- **The pair in either order:** a `frozenset` treats `[a, b]` and `[b, a]` as equal.
- **Comparing only the ends** is enough, because they are different people whenever there are two or more.
- **Store a copy** of the row.

## Other approaches

- **`itertools.permutations` and a check:** a few lines, but always n! orders, even if nearly nobody gets along.
- **Give up earlier:** if nobody who is left has a name after the first one, the row can only end with a smaller name. That saves part of the mirrored half.
- **If only the number were asked**, dynamic programming over sets of people would do: O(2^n · n²).
