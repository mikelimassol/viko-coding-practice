The computer of a lift writes down every trip as a number of floors: `3` is a trip three floors up, and `-2` one of two floors down. To find a fault, an engineer looks for parts of the list that took the lift a certain distance.

## Your task

`trips` lists the trips in order. A **stretch** is a part of the list with **at least two trips**, one right after the other. Return how many stretches leave the lift exactly `target` floors higher than where the stretch began.

- If `target` is negative, the lift has to end up lower. If it is 0, the lift has to come back to the same floor.
- Stretches may overlap, and each one counts, even if another one has the same trips in it.
