# Time O(n + r) for n items and r ranks, space O(n).
def kth_cheapest_item(prices, ranks):
    cheapest_first = []
    # Nodes whose left part is being visited. They come after it.
    waiting = []
    node = prices
    while waiting or node is not None:
        while node is not None:
            waiting.append(node)
            node = node.left
        node = waiting.pop()
        cheapest_first.append(node.val)
        node = node.right
    count = len(cheapest_first)
    return [cheapest_first[rank - 1] if rank <= count else None for rank in ranks]
