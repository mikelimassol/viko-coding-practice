A team goes to the theatre and has booked one row with exactly as many seats as there are people. Some colleagues talk through every performance when they sit next to each other, so they have to be kept apart.

## Your task

`people` holds the names, and each pair `[a, b]` in `apart` means that `a` and `b` can't sit **next to each other**. Return **every possible seating**, as a list of names from one end of the row to the other.

- A seating and the same one read from the other end count as **one**. Return the version that comes first alphabetically, which is the one whose first name comes before its last name.
- Sort the seatings alphabetically as well: by the first name, then by the second, and so on.
- The same pair may be listed more than once, in either order.
- If no seating is possible, return an empty list. One person alone always has one.
