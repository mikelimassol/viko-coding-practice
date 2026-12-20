"""Slow but obviously correct. It must time out on the large cases."""


def queue_late_arrivals(queue, late):
    waiting = len(queue) - len(late)
    for person in late:
        # Behind everyone of the same group or an earlier one.
        place = 0
        while place < waiting and queue[place][0] <= person[0]:
            place += 1
        for behind in range(waiting, place, -1):
            queue[behind] = queue[behind - 1]
        queue[place] = person
        waiting += 1
