"""Slow but obviously correct. It must time out on the large cases."""


def change_combinations(coins, amount):
    if not coins:
        return 1 if amount == 0 else 0
    value, count = coins[0]
    ways = 0
    for used in range(count + 1):
        if used * value <= amount:
            ways += change_combinations(coins[1:], amount - used * value)
    return ways
