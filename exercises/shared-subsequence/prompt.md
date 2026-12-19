Two friends have each made a playlist for a trip. They want to listen to the same music at the same time, so each of them deletes songs until both lists are the same. Of course, they want to keep as much music as possible.

## Your task

`first` and `second` are the two playlists, and `minutes` is a dictionary with the length of each song. Return the **highest number of minutes** that the list can still have when both have become **the same**.

- Songs can only be deleted. Their **order** can't be changed.
- The same song can be on a list more than once, and counts each time.
- It is the minutes that count, not the number of songs.
- If no song can stay, return 0.
