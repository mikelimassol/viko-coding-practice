A college lets students take one course at a time. Some courses can only be taken after others, and the student office wants to print a single recommended order for everyone.

## Your task

Each prerequisite is a pair `[course, needed]`, which means that `needed` must be finished before `course` can be taken. Return all the `courses` in the order to take them.

- Whenever several courses are available, take the one that comes **first alphabetically**.
- If it is impossible to finish every course, return an empty list.
