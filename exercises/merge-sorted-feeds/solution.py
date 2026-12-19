from heapq import heapify, heappop, heapreplace


# Time O(n log k) for n posts in k feeds, space O(k) besides the result.
def merge_sorted_feeds(feeds):
    # The next post of each feed. The feed's number settles ties, because nodes
    # can't be compared.
    upcoming = [(post.val, number, post) for number, post in enumerate(feeds) if post]
    heapify(upcoming)
    front = last = ListNode()
    while upcoming:
        value, number, post = upcoming[0]
        if last is front or value != last.val:
            last.next = ListNode(value)
            last = last.next
        if post.next is None:
            heappop(upcoming)
        else:
            heapreplace(upcoming, (post.next.val, number, post.next))
    return front.next
