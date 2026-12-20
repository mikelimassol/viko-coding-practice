## Idea

All the deliveries to one customer have to be in the same part. So a part that contains a customer must go on at least until the last delivery to them. As soon as no customer in the part needs more room, cut.

## How the code works

1. `last` stores the position of the last delivery to each customer.
2. While walking through the log, `end` is the furthest last position of any customer in the current part.
3. When the current position is `end`, the part is complete. Its length and number of customers are stored.
4. The next part starts right after it, with a new set of customers.

## Why it is correct

The part can't end before `end`, because some customer in it has a delivery there. It can end at `end`, because all its customers are finished by then. Cutting at the first chance gives the shortest part possible, and leaves the most for the others. So there are as many parts as possible.

## Complexity

- **Time:** O(n), two passes.
- **Space:** O(c) for c customers.

## Edge cases and easy mistakes

- **`end` can grow while walking**, because new customers come in on the way. Looking only at the first customer of a part isn't enough.
- **A customer with one delivery** may be a part of their own.
- **An empty log** gives an empty list.
- `end` doesn't need a reset: the next position is already greater.

## Other approaches

- **Merge intervals:** each customer covers the range from their first to their last delivery. Ranges that overlap belong together. The same result in O(n + c log c), and a good way to understand the task.
- **Count what is left:** lower a counter for each delivery, and cut when no customer in the part has any left.
