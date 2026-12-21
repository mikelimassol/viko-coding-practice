## Idea

Give every different team structure a number. Two teams with the same job at the top and the same numbers on the left and the right are the same. So comparing whole teams becomes comparing three values.

## How the code works

1. `number_of` first gets the numbers of both sides, with 0 for an empty place.
2. `structure` is the job with these two numbers. A new structure gets the next free number, and a known one keeps its own.
3. `counts` notes how often each number comes up.
4. The team is numbered first, and the counter is emptied. Then the company is counted.
5. The answer is how often the team's number appears in the company.

## Why it is correct

The numbers are given out from the bottom up. If two nodes get the same number, they have the same job and the same numbers below them, so by the same argument their parts are equal all the way down. If two parts are equal, they get the same numbers at each step. So one number stands for exactly one structure.

## Complexity

- **Time:** O(n) for both charts together, since each node needs one lookup.
- **Space:** O(n) for the table.

## Edge cases and easy mistakes

- **Nobody extra:** people below the team's lowest positions make it a different structure.
- **Left and right** are different, and the order in the tuple keeps them apart.
- **The team's own nodes** must not be counted, hence `counts.clear()`. The numbers have to stay.
- **The team may appear inside itself**, for example in long chains. Each place counts.

## Other approaches

- **Compare the team at every node:** O(n · m) for a team of m people. Simple, and fast in most cases. Charts with the same job everywhere are the slow ones.
- **Write each part as text** and compare: easy, but the texts get long, which makes it O(n²) for deep charts. Names and empty places must be marked clearly.
- **Hash values** instead of numbers: fast, but two different structures could share a value.
