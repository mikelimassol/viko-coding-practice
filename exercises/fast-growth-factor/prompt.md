A laboratory grows bacteria. Every day, two things happen, in this order: the number of bacteria is **multiplied by `factor`**, and then the laboratory **puts in `added` more**.

The laboratory wants to know the number after a very long time. That number is gigantic, so only the remainder is asked for.

## Your task

There are `start` bacteria at first. Return the number of bacteria after `days` days, **modulo `modulus`**.

- After 0 days, the number is still `start`. Return it modulo `modulus` as well.
- There can be so many days that going through them one by one would take years.
