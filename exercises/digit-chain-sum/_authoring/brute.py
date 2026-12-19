"""Slow but obviously correct. It must time out on the large cases."""


def digit_chain_sum(first, second, base):
    total = number(first, base) + number(second, base)
    front = end = ListNode(total % base)
    while total >= base:
        total //= base
        end.next = ListNode(total % base)
        end = end.next
    return front


def number(node, base):
    value = 0
    position = 0
    while node is not None:
        value += node.val * base**position
        position += 1
        node = node.next
    return value
