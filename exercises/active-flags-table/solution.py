from itertools import accumulate


# Time O(2^flags + ranges), space O(2^flags).
def active_flags_table(loads, ranges):
    table = [0]
    for load in loads:
        # The next settings are the same as all those before, with one more flag on.
        table += [setting + load for setting in table]
    # before[n] is the total load of the settings before n.
    before = [0, *accumulate(table)]
    return [before[last + 1] - before[first] for first, last in ranges]
