## Idea

A set holds each element at most once, and the order doesn't matter. This solution keeps the elements in a list, and builds most methods on one question: is this element in the set?

## How the code works

1. The elements are copied into a list, so later changes to the argument don't affect the set.
2. `__contains__` and `__iter__` make `in` and `for` work on the set. The other methods use them.
3. `add` only appends an element that isn't there yet.
4. `intersection`, `__sub__` and `__add__` build a new set and leave both originals unchanged.
5. `__eq__` checks that each set is a subset of the other.

## Why it is correct

Two sets are equal if every element of one is in the other, and the reverse. Neither the order nor repeated elements in the list play a part in that. Intersection and difference go through one set and keep what is, or isn't, in the other, which is their definition.

## Complexity

- **Time:** O(n) for `in` and `add`, because the list is searched. The operations on two sets of n elements are therefore O(n²).
- **Space:** O(n).

## Edge cases and easy mistakes

- **The empty set** is a subset of every set, and has no elements in common with any. `all` of nothing is `True`, so both work by themselves.
- **Repeated elements in the constructor** stay in the list here. Every method still gives the right answer, but a length would be wrong.
- **A default of `[]`** in the signature would be shared by all sets, hence `None`.
- A class that defines `__eq__` without `__hash__` can't be put into a set or used as a key.

## Other approaches

- **A hash table:** use the keys of a dictionary, which takes `in` and `add` to O(1) on average and the operations to O(n). This is how Python's own `set` works.
- **A sorted list:** `in` takes O(log n) with a binary search, and two sets can be merged in O(n). The elements need an order.
