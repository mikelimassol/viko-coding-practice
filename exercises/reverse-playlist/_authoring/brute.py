"""Slow but obviously correct. It must time out on the large cases."""


def reverse_playlist(songs, first, last):
    length = 0
    node = songs
    while node is not None:
        length += 1
        node = node.next
    last = min(last, length - 1)
    while first < last:
        one, other = node_at(songs, first), node_at(songs, last)
        one.val, other.val = other.val, one.val
        first += 1
        last -= 1
    return songs


def node_at(node, position):
    for _ in range(position):
        node = node.next
    return node
