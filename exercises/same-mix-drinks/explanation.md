## Idea

Two drinks are the same if their sorted ingredient lists are the same. Use the sorted list as the key of a dictionary, and all equal drinks end up in the same group.

## How the code works

1. The portions of each drink are sorted and turned into a tuple.
2. The name is added to the group with this key. `defaultdict(list)` creates new groups by itself.
3. Groups with a single drink are left out of the result.

## Why it is correct

Sorting removes the order, and keeps how often each ingredient appears. So two keys are equal exactly when the mixes are the same.

A dictionary keeps its keys in the order in which they were added. A group is created by its first drink, so the groups are in the right order, and so are the names, because they are appended in the order of the menu.

## Complexity

- **Time:** O(d · p log p) for d drinks with up to p portions.
- **Space:** O(d · p) for the keys.

## Edge cases and easy mistakes

- **A `set` as the key is wrong:** it forgets the number of portions, so two shots of rum would equal one.
- **A list can't be a key**, because it can change. Use a tuple.
- **Joining the names into one string** is risky without a separator: `["ab", "c"]` and `["a", "bc"]` would look the same.
- Upper and lower case are different, so don't change the case.

## Other approaches

- **Count instead of sort:** `frozenset(Counter(portions).items())` is a key in O(p). It is only faster for long lists.
- **Compare every pair of drinks:** O(d²), too slow for a long menu.
