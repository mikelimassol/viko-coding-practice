## Idea

If there is enough fuel in total, a start exists. To find it, drive once from station 0 and note the balance. Whenever the tank would go below zero, none of the stations so far can be the start, so begin again at the next one.

## How the code works

1. If all the fuel together is less than what is needed, return `None`.
2. `tank` adds up the fuel minus what the road takes.
3. If it falls below 0, `start` becomes the next station and the tank is emptied.
4. After one round over the list, `start` is the answer.

## Why it is correct

Say the drive from `start` fails after station `s`. Every station in between was reached with a tank that was empty or better. Starting there with an empty tank can't go any further, so all of them fail as well, and they can be skipped together.

At the end, all the stations before the last `start` are ruled out. The drive from there to the end of the list never goes below 0. As the total is enough, what is left over at the end covers the part from station 0 up to `start`. So the round works, and it is the lowest possible number.

## Complexity

- **Time:** O(n).
- **Space:** O(1).

## Edge cases and easy mistakes

- **The tank may be empty on arrival**, so only `tank < 0` is a failure.
- **The check of the total** is needed. Without it, `start` could even be a station that doesn't exist.
- **A single station:** the road leads back to itself, and the same rule holds.
- **The station with the most fuel** isn't always the right start, and neither is the one with the best balance.

## Other approaches

- **Try every station:** O(n²), good for checking.
- **The lowest point:** start right after the place where the running total over the whole round is lowest. The same O(n), and a nice way to see why it works. Take the first such place for the lowest number.
