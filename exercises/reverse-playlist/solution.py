# Time O(n), space O(1).
def reverse_playlist(songs, first, last):
    # A node in front, so that position 0 is not a special case.
    front = ListNode(next=songs)
    before = front
    for _ in range(first):
        if before.next is None:
            return songs
        before = before.next
    # This song ends up last in its part. The songs after it move to the part's start.
    moved_back = before.next
    for _ in range(last - first):
        if moved_back is None or moved_back.next is None:
            break
        song = moved_back.next
        moved_back.next = song.next
        song.next = before.next
        before.next = song
    return front.next
