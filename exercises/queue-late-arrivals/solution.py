# Time O(queue), space O(1).
def queue_late_arrivals(queue, late):
    # From the back, because the free places are there, so nobody is overwritten.
    place = len(queue) - 1
    waiting = len(queue) - len(late) - 1
    arriving = len(late) - 1
    # Once all the late arrivals have a place, the others are already right.
    while arriving >= 0:
        if waiting >= 0 and queue[waiting][0] > late[arriving][0]:
            queue[place] = queue[waiting]
            waiting -= 1
        else:
            queue[place] = late[arriving]
            arriving -= 1
        place -= 1
