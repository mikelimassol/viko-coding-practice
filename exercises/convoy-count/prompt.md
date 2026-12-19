Boats travel along a narrow canal to the lock at its end. They all go in the same direction, and there is no room to overtake. When a faster boat catches up with a slower one, it has to stay right behind it for the rest of the way, at the same speed. Boats that travel together like this are a **convoy**. A boat on its own is a convoy too.

## Your task

The canal is `length` metres long, and each entry of `boats` is `[position, speed]`: how many metres the boat has already travelled, and how fast it would go with a free canal. Return the **number of boats in each convoy** that arrives at the lock, starting with the convoy that arrives first.

- The boats are in no particular order in the list.
- A boat that catches up **exactly at the lock** still belongs to the convoy.
- A boat that catches up takes no room, so it is at the same place as the one in front.
- Without boats, return an empty list.
