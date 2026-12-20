## Idea

Keep the ten frames and the bonus throws apart. Each frame knows its own throws and whether it is a strike, a spare or neither. The score is worked out only at the end, when all the throws that count as bonuses are known.

## How the code works

1. `Frame` collects its throws, and says when it is closed: after two throws, or when ten pins are down.
2. `roll` passes the throw to the current frame, and moves to the next frame when that one is closed.
3. After the tenth frame, `roll_bonus` takes over. It checks that bonus throws are allowed, how many, and that two of them don't knock down more pins than there are.
4. `next_throws` lists all the throws after a frame. A strike adds the next two, a spare the next one.
5. `score` refuses to count a game that isn't finished.

## Why it is correct

Each frame scores its own pins, plus the bonus that the rules give it. The throws after a frame are listed in order, whatever frames they belong to, so a strike followed by another strike correctly takes one throw from each. Bonus throws aren't a frame of their own, so they only count as a bonus for the tenth.

## Complexity

- **Time:** O(1), because a game has at most 21 throws.
- **Space:** O(1) for the same reason.

## Edge cases and easy mistakes

- **The tenth frame:** a strike earns two more throws, a spare one, and an open frame none.
- **Bonus throws** after a strike may add up to more than 10 only if the first of them is a strike.
- **0 and then 10** is a spare, not a strike, because it took two throws.
- Scoring too early must raise an error, also when only a bonus throw is missing.
- Moving to the next frame after every second throw breaks at the first strike.

## Other approaches

- **One flat list of throws:** go through ten frames with an index, adding 1 after a strike and 2 otherwise, and look ahead in the list. This is much shorter, and the usual interview answer. The checks for wrong input are then done on their own.
- **Keep a running score** with the open bonuses. Useful for a live scoreboard, but harder to get right.
