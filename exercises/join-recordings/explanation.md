## Idea

Sort the clips by their start. Then every clip either continues the recording that is being built, or starts a new one. It can't belong to an earlier recording, because those have already ended.

## How the code works

1. Go through the sorted clips.
2. If a clip starts at or before the end of the latest recording, it belongs to it. The end becomes the later of the two, and the counter goes up by one.
3. Otherwise it starts a new recording with a count of 1.

## Why it is correct

The starts only go up. If a clip starts after the end of the latest recording, so do all the clips that follow, and that recording is finished. If it starts before, it overlaps with or touches the part up to that end. So clips are in the same recording exactly when a chain of clips connects them.

## Complexity

- **Time:** O(n log n) for sorting n clips.
- **Space:** O(n).

## Edge cases and easy mistakes

- **A clip inside another one** ends earlier than the recording, so use `max`. Simply taking the end of the newest clip makes the recording too short.
- **Touching** counts as belonging together, so it is `<=`.
- **The same clip twice** counts twice.
- **No clips** give an empty list.

## Other approaches

- **Count starts and ends along the time:** +1 at a start, -1 at an end, and a recording ends at 0. At the same moment, starts must come before ends here. Useful when you also need to know how many clips overlap.
- **Union-find** for every pair that overlaps: O(n²), far more than is needed.
- **Compare each clip with all recordings** without sorting: O(n²), and recordings may have to be joined later.
