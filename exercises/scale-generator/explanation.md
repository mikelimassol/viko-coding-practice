## Idea

There are twelve notes, which repeat in a circle. Turn the circle so that it starts with the tonic. An interval pattern is then just a list of steps along it.

## How the code works

1. The constructor chooses the notes with sharps or with flats, depending on the tonic.
2. `_reorder_chromatic_scale` cuts the list at the tonic and puts the first part at the end.
3. `chromatic` returns this list.
4. `interval` starts at position 0 and moves on by 1, 2 or 3 notes for `m`, `M` and `A`. The position in `ASCENDING_INTERVALS` plus 1 is the size of the step.
5. The tonic is added at the end to close the scale.

## Why it is correct

Both lists hold the same twelve notes with different names, so every tonic is found in the list that is chosen for it. A full scale covers twelve half steps. Each note is added before the step, so the positions stay inside the list, and the last step leads back to the tonic, which is added by hand.

## Complexity

- **Time:** O(1), because there are always twelve notes.
- **Space:** O(1).

## Edge cases and easy mistakes

- **Upper and lower case matter** for the choice: `F` is major and `f` is minor, and they are looked up before the tonic is written with a capital.
- **`capitalize`** turns `bb` into `Bb`. `upper` would give `BB`, which isn't a note.
- **The last note** is the tonic again, so a scale with seven intervals has eight notes.

## Other approaches

- **Go round with the remainder:** `notes[(start + offset) % 12]` needs no new list.
- **`itertools.accumulate`** over the step sizes gives all the positions at once.
- **A dictionary `{"m": 1, "M": 2, "A": 3}`** is clearer than positions in a list.
