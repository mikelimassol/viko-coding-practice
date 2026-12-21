## Idea

Store the position and the direction. Number the directions clockwise from 0 to 3, so that a turn to the right is plus one, and a turn to the left is minus one.

## How the code works

1. `Compass` stores the direction, and turns by moving one place in the list.
2. `advance` changes one coordinate, depending on the direction.
3. `move` goes through the commands, and looks up the method for each letter in a dictionary.
4. `direction` and `coordinates` are properties, so they are read without brackets.

## Why it is correct

The directions are in the order in which they follow each other when turning right. After WEST comes NORTH again, hence `% 4`. To the left, the index can become `-1`, and that is the last entry in Python: WEST, as it should be.

## Complexity

- **Time:** O(n) for n commands.
- **Space:** O(1).

## Edge cases and easy mistakes

- **North is plus on the y axis**, not minus as on a screen.
- **Unknown commands** are ignored here.
- **The methods in the dictionary** are written without brackets. They are only called later.
- **`coordinates`** is a tuple.

## Other approaches

- **A table of steps:** `STEPS = {NORTH: (0, 1), EAST: (1, 0), ...}` replaces the four cases in `advance`. Shorter, and easy to extend.
- **Without a `Compass` class:** `self.direction = (self.direction + 1) % 4`, and `- 1` for the left. One class is enough for this task.
- **Complex numbers:** the position and the direction as one number each. Turning left is multiplying by `1j`. Very short, but it needs explaining.
