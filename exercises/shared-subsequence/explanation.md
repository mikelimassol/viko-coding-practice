## Idea

Compare the two playlists song by song. If the current songs are the same, keep the song. If not, one of them has to go, so take the better of the two cases. The results for shorter lists are stored in a table.

## How the code works

1. `best[i]` is the highest number of minutes for the songs of `first` so far and the first `i` songs of `second`.
2. For each song of `first`, a new row is built from the old one.
3. If both songs are equal, the value is the one without both of them, plus the minutes of the song.
4. Otherwise it is the larger of two values: without the song of `first`, or without the one of `second`.
5. The last entry covers both whole lists.

## Why it is correct

If the last songs are different, they can't both stay at the end, so at least one is deleted. Both cases are in the table.

If they are equal, keeping both as a pair is never worse: in any solution that doesn't do this, the last songs could be paired without losing anything, because a song lasts at least 0 minutes.

## Complexity

- **Time:** O(f · s) for lists of f and s songs.
- **Space:** O(s).

## Edge cases and easy mistakes

- **Minutes, not songs:** one long song may be better than two short ones.
- **The same song several times** may be paired only once each. The diagonal value takes care of that.
- **Sets don't work**, because the order matters.
- **Reading the new row by mistake** for the diagonal value could count a song twice, hence `previous`.

## Other approaches

- **A full table:** needed if you also want the songs themselves. Walk back from the last entry.
- **Recursion with `cache`** over two positions: the easiest to write, limited in depth.
- **If each song appears only once in a list**, the task turns into a rising sequence of positions, which is faster with a suitable data structure.
