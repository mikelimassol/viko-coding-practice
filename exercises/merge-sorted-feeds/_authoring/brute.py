"""Slow but obviously correct. It must time out on the large cases."""


def merge_sorted_feeds(feeds):
    feeds = list(feeds)
    merged = []
    while any(post is not None for post in feeds):
        lowest = min(post.val for post in feeds if post is not None)
        merged.append(lowest)
        for number, post in enumerate(feeds):
            while post is not None and post.val == lowest:
                post = post.next
            feeds[number] = post
    first = None
    for value in reversed(merged):
        first = ListNode(value, first)
    return first
