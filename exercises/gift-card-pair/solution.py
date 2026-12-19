# Time O(n), space O(n).
def gift_card_pair(prices, card):
    # The first position of each price seen so far.
    positions = {}
    for position, price in enumerate(prices):
        if card - price in positions:
            return [positions[card - price], position]
        positions.setdefault(price, position)
    return None
