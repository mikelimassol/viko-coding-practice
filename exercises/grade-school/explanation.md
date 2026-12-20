## Idea

Store which grade each student is in, in one dictionary. A name can be a key only once, so a student can't be in two grades. The sorted lists are built when someone asks for them.

## How the code works

1. `add_student` checks whether the name is already known. It stores the student if not, and records `True` or `False` in a list.
2. `added` returns that list and starts a new one.
3. `roster` first groups the names by grade. With a grade given, it returns that group, sorted.
4. Without a grade, it goes through the grades in order, sorts the names of each, and joins them into one list.
5. `grade` is the roster of a single grade.

## Why it is correct

The names are the keys, so every student appears once, with the grade from their first entry. Sorting the grades and then the names inside each gives the order that the task asks for.

## Complexity

- **Time:** O(1) for `add_student`, and O(n log n) for `roster` with n students.
- **Space:** O(n).

## Edge cases and easy mistakes

- **A student who is added twice**, even to another grade, stays where they were, and the second attempt is recorded as `False`.
- **A grade without students** gives an empty list.
- **Returning the internal list** would let callers change it. `roster` always builds a new one.
- `self.db.get(name, 0)` treats a stored grade of 0 as missing. `name not in self.db` says what is meant, and is safer.

## Other approaches

- **Sort by two keys:** `sorted(self.db, key=lambda name: (self.db[name], name))` gives the whole roster in one line.
- **A dictionary from grade to a sorted list**, kept in order with `insort`: faster to read, slower to add, and the check for duplicates needs a set of its own.
