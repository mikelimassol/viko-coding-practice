# Time O(n), space O(1).
def weave_playlist(songs):
    length = 0
    node = songs
    while node is not None:
        length += 1
        node = node.next
    # One song in three comes from the back.
    from_back = length // 3
    if from_back == 0:
        return songs

    # Cut the list in two, after the last song that is taken from the front.
    end = songs
    for _ in range(length - from_back - 1):
        end = end.next
    node = end.next
    end.next = None

    # Turn the second part around, so that it starts with the last song.
    classics = None
    while node is not None:
        node.next, classics, node = classics, node, node.next

    # Put each classic behind the next two songs of the first part.
    node = songs
    while classics is not None:
        classic = classics
        classics = classics.next
        second = node.next
        classic.next = second.next
        second.next = classic
        node = classic.next
    return songs
