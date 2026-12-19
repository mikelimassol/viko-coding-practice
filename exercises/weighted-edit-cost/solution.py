# Time O(old * new), space O(new).
def weighted_edit_cost(old, new, insert, delete, replace):
    # The cost of turning the letters of old so far into each beginning of new.
    costs = [insert * length for length in range(len(new) + 1)]
    for letter in old:
        previous = costs
        costs = [previous[0] + delete]
        for position, wanted in enumerate(new):
            change = 0 if letter == wanted else replace
            costs.append(
                min(
                    previous[position] + change,
                    previous[position + 1] + delete,
                    costs[position] + insert,
                )
            )
    return costs[-1]
