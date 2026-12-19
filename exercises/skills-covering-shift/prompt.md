A rescue service has one long on-call list. Everybody on it has a single skill. To start a shift, the planner phones a block of people who are **next to each other** on the list, and wants to wake as few people as possible.

## Your task

`on_call` holds the skill of each person, in list order. `required` says how many people are needed for each skill. Return the **shortest block that has enough people for every required skill**, as the positions `[first, last]`, counted from 0.

- The block may contain more people than needed, and skills that nobody asked for.
- If several blocks are equally short, return the one that starts first.
- If even the whole list is not enough, return an empty list.
