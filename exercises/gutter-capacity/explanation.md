## Idea

Water above a section rises to the lower of two walls: the highest section to its left and the highest to its right. Walk inwards from both ends with two pointers. On the side whose wall is lower, the water level is already certain, even though the middle of the roof hasn't been seen yet.

## How the code works

1. `left` and `right` start at the two ends. `left_wall` and `right_wall` hold the highest section seen so far from each side.
2. Each round handles one section, on the side with the lower wall.
3. That side's wall is raised first if the section is higher, so `depth` is `wall - height` and never negative.
4. The depth is added to `total`. `deepest` and `section` are updated when the depth is larger, or equal and further to the left.
5. The pointer moves inwards. The loop ends once every section has been handled.

## Why it is correct

Suppose `left_wall <= right_wall`. The section at `left` has `left_wall` as its highest section on the left. On its right there is at least one section as high as `right_wall`, so the right side can't be what limits the water. The level is therefore exactly `left_wall`, whatever is further in. The other side works the same way, mirrored.

## Complexity

- **Time:** O(n), because every round handles one section.
- **Space:** O(1): a few numbers, however long the roof is.

## Edge cases and easy mistakes

- **Ties:** the sections are visited from both ends, not from left to right. An equally deep section found later may have a lower position, so the code compares positions.
- **No water:** `deepest` stays 0 and `section` stays `None`. The check `depth == deepest > 0` stops a dry section from being chosen, and from being compared with `None`.
- Roofs with fewer than three sections, and roofs that only rise or only fall, hold no water.
- A common mistake is to stop at `left < right`, which skips the last section. Here it is included.

## Other approaches

- **Two arrays:** store the highest section to the left and to the right of every position, then take the smaller. This is easier to understand and still O(n) time, but needs O(n) space.
- **Monotonic stack:** fill the water layer by layer whenever a higher section closes a basin. It is O(n) time and space, but it makes the depth of a single section harder to get.
- **Brute force:** search for both walls again for each section. That is O(n²).
