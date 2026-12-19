# Time O(n), space O(1).
def loop_detector(route):
    slow = fast = route
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            # Both are in the loop, because only there the faster one can catch up.
            return [loop_start(route, slow), loop_length(slow)]
    return None


def loop_start(route, meeting):
    # When they met, fast had made twice as many steps as slow, so the steps slow made
    # are a whole number of rounds. Walk on from the meeting point, and at the same
    # pace from the first stop: the one that continues is always that many steps ahead.
    # So as soon as the other one enters the loop, at its start, they are together.
    position = 0
    while route is not meeting:
        route = route.next
        meeting = meeting.next
        position += 1
    return position


def loop_length(stop):
    length = 1
    node = stop.next
    while node is not stop:
        node = node.next
        length += 1
    return length
