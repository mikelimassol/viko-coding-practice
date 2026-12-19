# Time O(kinds * amount * count), space O(amount).
def change_combinations(coins, amount):
    # In how many ways each total can be made with the kinds of coins so far.
    ways = [1] + [0] * amount
    for value, count in coins:
        # Each total is made up of some coins of this kind, and the others before.
        ways = [
            sum(ways[total - used * value] for used in range(most(value, count, total)))
            for total in range(amount + 1)
        ]
    return ways[amount]


def most(value, count, total):
    # How many choices there are for the number of coins, with none as the first.
    return min(count, total // value) + 1
