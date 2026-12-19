# Time O(log(days)), space O(1).
def fast_growth_factor(start, factor, added, days, modulus):
    number = start % modulus
    # factor and added always describe one block of days: 1 day, then 2, 4, 8, ...
    while days > 0:
        if days % 2 == 1:
            number = (number * factor + added) % modulus
        # The same block twice in a row is a block of twice as many days.
        added = (added * factor + added) % modulus
        factor = factor * factor % modulus
        days //= 2
    return number
