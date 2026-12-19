"""Slow but obviously correct. It must time out on the large cases."""


def gift_card_pair(prices, card):
    for later in range(len(prices)):
        for earlier in range(later):
            if prices[earlier] + prices[later] == card:
                return [earlier, later]
    return None
