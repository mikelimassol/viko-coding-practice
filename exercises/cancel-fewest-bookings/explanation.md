## Idea

Cancelling as few as possible means keeping as many as possible. Always keep the booking that ends first: it leaves the most time for the rest.

## How the code works

1. Sort the bookings by their end.
2. `free_from` is the first minute in which the hall is clean and free.
3. If a booking starts then or later, it is kept, and `free_from` becomes its end plus the cleaning time.
4. Otherwise it is cancelled.

## Why it is correct

Take any best plan, and compare its first booking with the one that ends first of all. The second ends no later, so swapping the first for it can't disturb any of the others. So there is always a best plan that keeps the booking that ends first. The same argument works again for the bookings that can still follow, and so on to the end.

## Complexity

- **Time:** O(n log n) for the sort, and O(n) for the walk.
- **Space:** O(n) for the sorted copy.

## Edge cases and easy mistakes

- **Sorting by the start is wrong:** one long booking that starts early could block many short ones. Sorting by length is wrong too.
- **Cleaning is only needed between bookings**, so it is added to the end and not counted as part of the booking.
- **Starting exactly when the cleaning is done** is allowed, so the comparison is `>=`.
- **Two bookings for the same time:** only one can stay.

## Other approaches

- **Sort by the start**, and when two collide, cancel the one that ends later. Also right, and useful if the list is already sorted by the start.
- **Dynamic programming:** the most bookings that can be kept up to each one, with a binary search. O(n log n), and needed as soon as the bookings have different values.
