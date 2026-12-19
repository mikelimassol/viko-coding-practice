# Time O(n), space O(n).
def largest_billboard(heights):
    best = None
    best_rank = (0, 0)
    # Boards that can still grow to the right, as (first building, height), rising.
    growing = []
    for position, height in enumerate([*heights, 0]):
        first = position
        while growing and growing[-1][1] >= height:
            # This building is too low, so the board ends just before it.
            first, board_height = growing.pop()
            width = position - first
            rank = (width * board_height, width)
            if board_height > 0 and rank > best_rank:
                best_rank = rank
                best = [first, position - 1, board_height]
        # A lower board also fits on the taller buildings before it.
        growing.append((first, height))
    return best
