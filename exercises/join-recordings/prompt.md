Several cameras film the same street, and each of them only records when something moves. The clips arrive in no particular order. The police want to know for which times there is a recording at all.

## Your task

Each clip is `[start, end]` in seconds. Join all the clips that belong together, and return the recordings that this gives, sorted by start. Each one is `[start, end, clips]`, where `clips` is the number of clips that it was joined from.

- Clips belong together if they **overlap**, or if one begins **at the very moment** when the other ends.
- This goes on from clip to clip: if the first belongs with the second, and the second with the third, all three make one recording.
- The same clip can be in the list twice, and then both count.
