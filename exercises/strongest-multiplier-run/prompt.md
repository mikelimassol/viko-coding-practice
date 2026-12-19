In a game show, a wheel shows a multiplier in every round. It can be negative or even 0. At the end, the player picks a **run of rounds in a row**, and their score is all the multipliers of the run **multiplied together**.

## Your task

`multipliers` holds the multiplier of each round. Return `[score, rounds]`: the **highest score** that is possible, and the number of rounds in the **shortest** run that gives it.

- A run has at least one round.
- If every score is negative, the highest one is negative too.
