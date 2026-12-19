# Time O(n), space O(n) for the two shorter streets.
def house_heist_planner(amounts, circle):
    if circle and len(amounts) > 1:
        # The first and the last house can't both be visited, so one is left out.
        return max(best_in_row(amounts[1:]), best_in_row(amounts[:-1]))
    return best_in_row(amounts)


def best_in_row(amounts):
    # The best totals up to the house before the last one, and up to the last one.
    before = best = 0
    for amount in amounts:
        before, best = best, max(best, before + amount)
    return best
