# Time O(n), space O(1).
def most_profitable_stretch(results):
    best = None
    most = shortest = 0
    # The best stretch that ends on the current day.
    first = 1
    total = 0
    for day, result in enumerate(results, start=1):
        # The days before are only worth keeping if they add something.
        if total <= 0:
            first = day
            total = 0
        total += result
        length = day - first + 1
        if best is None or total > most or (total == most and length < shortest):
            best = [first, day]
            most = total
            shortest = length
    return best
