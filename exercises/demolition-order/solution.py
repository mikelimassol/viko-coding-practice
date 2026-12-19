# Time O(n^3), space O(n^2).
def demolition_order(length, buildings):
    # The two ends of the street count as buildings that always stand.
    places = [0, *(position for position, _ in buildings), length]
    days = [0, *(needed for _, needed in buildings), 0]
    # cost[left][right] is for everything between these two, while both are standing.
    cost = [[0] * len(places) for _ in places]
    for distance in range(2, len(places)):
        for left in range(len(places) - distance):
            right = left + distance
            closed = places[right] - places[left]
            # Whichever building is the last one, it parts the others into two groups
            # that have nothing to do with each other.
            cost[left][right] = min(
                cost[left][last] + cost[last][right] + days[last] * closed
                for last in range(left + 1, right)
            )
    return cost[0][-1]
