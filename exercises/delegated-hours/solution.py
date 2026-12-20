# Time O(tasks and groups), space O(depth).
def delegated_hours(plan):
    return hours(plan, 1)


def hours(group, times):
    total = 0
    for item in group:
        if isinstance(item, list):
            # Inside a group of two or more, everything counts once more.
            total += hours(item, times + (len(item) > 1))
        else:
            total += item * times
    return total
