# Time O(days + periods), space O(days).
def running_balance_queries(changes, periods):
    # totals[d] is the change over the first d days.
    totals = [0]
    for change in changes:
        totals.append(totals[-1] + change)
    days = len(changes)
    return [
        totals[min(last, days)] - totals[min(first - 1, days)]
        for first, last in periods
    ]
