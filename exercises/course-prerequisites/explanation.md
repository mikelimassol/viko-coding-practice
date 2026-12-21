## Idea

Count for each course how many prerequisites are still missing. Courses with none can be taken. Taking one lowers the count for the courses that need it, and new ones become available. A heap always gives the first available one in the alphabet.

## How the code works

1. `unlocks` lists for each course the ones that need it, and `missing` counts its open prerequisites.
2. All the courses with a count of 0 go into the heap.
3. Take the first one, add it to the order, and lower the count of every course that it unlocks.
4. A course whose count gets to 0 goes into the heap.
5. If some courses were never taken, return an empty list.

## Why it is correct

A course enters the heap only when all its prerequisites are in `order`, so the order is always allowed. The heap holds every course that could be taken at that moment, so its smallest one is the right choice.

If courses need each other in a circle, none of them ever gets to 0. If there is no circle, there is always a course that can be taken next, so all of them are.

## Complexity

- **Time:** O((c + p) log c) for c courses and p prerequisites.
- **Space:** O(c + p).

## Edge cases and easy mistakes

- **A circle** is found by comparing the lengths, with no separate check.
- **Sorting the courses once** isn't enough, because new ones become available on the way.
- **The same pair twice** is harmless: it is counted twice and lowered twice.
- **The direction of the pair:** `[course, needed]` means that `needed` comes first. Mixing it up reverses everything.

## Other approaches

- **A queue instead of the heap:** O(c + p), if any valid order is allowed.
- **Depth-first search:** add each course after everything that needs it, and reverse the list. Circles need three states per course, and the alphabetical rule is hard to keep.
- **`graphlib.TopologicalSorter`** from the standard library gives the available courses in groups. With a heap around it, it solves this task.
