A music player keeps its playlist as a linked list, in which each song points to the next one. Listeners can select a part of the playlist and have it played backwards, while everything around it stays the same.

## Your task

`songs` is the first node of the playlist, and the value of each node is a song number. Reverse the order of the songs **from position `first` to position `last`**, both included and counted from 0. Return the first node of the changed playlist.

- If the playlist ends before `last`, reverse everything from `first` to the end.
- If it ends before `first`, nothing changes.
- An empty playlist is `None`.
