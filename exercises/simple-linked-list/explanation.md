## Idea

Every node holds a value and a link to the next one. New values are added at the front, so the list works like a stack: the last one in is the first one out.

## How the code works

1. `Node` stores a value and the next node.
2. `push` links a new node to the old head and makes it the head.
3. `pop` takes the value of the head and moves the head one node on.
4. `LinkedIterator` remembers the current node and gives one value at a time. With it, `for` loops and `list()` work.
5. `reversed` builds a new list from this one.

## Why it is correct

`push` and `pop` only touch the head, and the rest of the chain isn't changed. Iterating goes from the newest value to the oldest. The new list pushes the values in this order, so the oldest one is pushed last and ends up at its front. That is why `LinkedList(self)` is already the reversed list.

## Complexity

- **Time:** O(1) for `push`, `pop`, `head` and `len`, and O(n) for iterating and reversing.
- **Space:** O(n).

## Edge cases and easy mistakes

- **An empty list** raises an `EmptyListException` for `head` and `pop`.
- **The order:** values from the constructor are pushed one by one, so the last one is the head.
- **`values=None`** instead of `values=[]`, because a default list would be shared.
- **The iterator is an object of its own**, so two loops over the same list don't disturb each other.

## Other approaches

- **A generator as `__iter__`:** `while node: yield node.value(); node = node.next()`. It replaces the whole iterator class.
- **Reverse in place** by turning the links round: O(1) extra space, but the original order is gone.
- **A Python list** with `append` and `pop` is the stack you would use in real code.
