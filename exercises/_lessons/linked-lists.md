## When to use it

When the data is a chain of nodes, each with a `val` and a `next`. You can't jump to the middle, so the techniques are about walking the chain with one or two pointers and rewiring `next` links without losing your place.

## How to spot it

- The input is a `ListNode`, shown as `1 → 2 → 3`.
- Reverse, merge, split, remove the nth node, or find a cycle.
- O(1) extra memory is required, which rules out copying the values into a list.

## Template

```python
def reverse(head):
    previous = None
    while head:
        following = head.next   # remember the rest before cutting the link
        head.next = previous
        previous, head = head, following
    return previous

def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            return True
    return False
```

A dummy node in front of the head (`dummy = ListNode(0, head)`) removes the special case of changing the first node.

## Common mistakes

- Overwriting `next` before saving it, which cuts off the rest of the list.
- Forgetting that an empty list is `None`.
- Comparing nodes with `==` when you mean the same node: use `is`.
- Gaps of one between two pointers: when removing the nth node from the end, move the leading pointer n steps first, then both together.
