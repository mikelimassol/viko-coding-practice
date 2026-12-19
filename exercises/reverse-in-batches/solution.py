# Time O(n), space O(1).
def reverse_in_batches(wagons, size):
    length = 0
    node = wagons
    while node is not None:
        length += 1
        node = node.next

    # A node in front, so that the first wagon is not a special case.
    front = ListNode(next=wagons)
    before = front
    # These wagons don't fill a batch.
    for _ in range(length % size):
        before = before.next
    for _ in range(length // size):
        # This wagon ends up last in its batch. The others move in front of it.
        last = before.next
        for _ in range(size - 1):
            wagon = last.next
            last.next = wagon.next
            wagon.next = before.next
            before.next = wagon
        before = last
    return front.next
