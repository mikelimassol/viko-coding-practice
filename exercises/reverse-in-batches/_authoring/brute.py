"""Slow but obviously correct. It must time out on the large cases."""


def reverse_in_batches(wagons, size):
    length = 0
    node = wagons
    while node is not None:
        length += 1
        node = node.next
    end = length
    while end >= size:
        first, last = end - size, end - 1
        while first < last:
            one, other = node_at(wagons, first), node_at(wagons, last)
            one.val, other.val = other.val, one.val
            first += 1
            last -= 1
        end -= size
    return wagons


def node_at(node, position):
    for _ in range(position):
        node = node.next
    return node
