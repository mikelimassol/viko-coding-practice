A software team stores every build it has ever released, but some builds were deleted to save space. An upgrade can only go one version at a time, so the team wants to know the longest stretch of versions with nothing missing.

## Your task

Given the stored `versions` in no particular order, find the **longest streak of versions that follow each other without a gap**, such as 10, 11, 12. Return it as `[first, last]`.

- The same version may be stored more than once. It still counts once.
- If several streaks are equally long, return the one with the **newest** (highest) versions.
- If nothing is stored, return an empty list.
