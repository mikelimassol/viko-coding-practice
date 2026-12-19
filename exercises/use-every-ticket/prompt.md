In a competition, you have won a pile of train tickets. Each of them is for one journey from one city to another, in that direction only. You want to make one long trip that uses **all of them**.

## Your task

Each ticket is `[origin, destination]`, and `start` is the city where you live. Find a trip that begins in `start` and uses **every ticket exactly once**, where each journey begins in the city where the one before it ended. Return the list of cities in the order of the trip, with `start` first.

- You may visit a city any number of times, and the trip can end anywhere.
- There may be several tickets for the same journey. Use every one of them.
- If several trips are possible, return the one that comes first when Python sorts the lists of cities.
- If there is no such trip, return `None`.
