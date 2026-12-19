"""Slow but obviously correct. It must time out on the large cases."""


def weave_playlist(songs):
    front = ListNode(next=songs)
    end = front
    while end.next is not None and end.next.next is not None:
        # Move the last song behind the next two.
        second = end.next.next
        if second.next is None:
            break
        before_last = second
        while before_last.next.next is not None:
            before_last = before_last.next
        last = before_last.next
        before_last.next = None
        last.next = second.next
        second.next = last
        end = last
    return front.next
