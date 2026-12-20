"""Slow but obviously correct. It must time out on the large cases."""


def delegated_hours(plan):
    return sum(tasks_in(plan)) + coordination(plan)


def coordination(group):
    # What the groups in this one add, each of them for all the work in it.
    total = 0
    for item in group:
        if isinstance(item, list):
            if len(item) > 1:
                total += sum(tasks_in(item))
            total += coordination(item)
    return total


def tasks_in(group):
    tasks = []
    for item in group:
        if isinstance(item, list):
            tasks += tasks_in(item)
        else:
            tasks.append(item)
    return tasks
